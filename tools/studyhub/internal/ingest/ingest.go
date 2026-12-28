package ingest

import (
	"database/sql"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"studyhub/internal/db"
)

type Stats struct {
	MetadataLoaded int
	Companies      int
	CSVFiles       int
	Appearances    int
	Duration       time.Duration
}

type lcAllResponse struct {
	StatStatusPairs []struct {
		Stat struct {
			FrontendID int    `json:"frontend_question_id"`
			Title      string `json:"question__title"`
			Slug       string `json:"question__title_slug"`
		} `json:"stat"`
		Difficulty struct {
			Level int `json:"level"`
		} `json:"difficulty"`
		PaidOnly bool `json:"paid_only"`
	} `json:"stat_status_pairs"`
}

func SyncMetadata(metaPath string) error {
	req, err := http.NewRequest(http.MethodGet, "https://leetcode.com/api/problems/all/", nil)
	if err != nil {
		return err
	}
	req.Header.Set("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) studyhub/1.0")

	client := &http.Client{Timeout: 30 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("leetcode API returned HTTP %d", resp.StatusCode)
	}

	if err := os.MkdirAll(filepath.Dir(metaPath), 0o755); err != nil {
		return err
	}
	out, err := os.Create(metaPath)
	if err != nil {
		return err
	}
	defer out.Close()

	_, err = io.Copy(out, resp.Body)
	return err
}

func Run(store *db.Store, repoDir, metaPath string) (Stats, error) {
	start := time.Now()
	var stats Stats

	tx, err := store.Conn.Begin()
	if err != nil {
		return stats, err
	}
	defer tx.Rollback()

	// Refresh company appearances cleanly without touching problems/user_progress
	if _, err := tx.Exec(`DELETE FROM company_appearances`); err != nil {
		return stats, err
	}

	stmtMetaProb, err := tx.Prepare(`
		INSERT INTO problems (slug, lc_id, title, difficulty, is_premium)
		VALUES (?, ?, ?, ?, ?)
		ON CONFLICT(slug) DO UPDATE SET
			lc_id = excluded.lc_id,
			title = excluded.title,
			difficulty = excluded.difficulty,
			is_premium = excluded.is_premium
	`)
	if err != nil {
		return stats, err
	}
	defer stmtMetaProb.Close()

	// 1. Seed canonical problems from lc_metadata.json (if present)
	if raw, err := os.ReadFile(metaPath); err == nil {
		var meta lcAllResponse
		if err := json.Unmarshal(raw, &meta); err != nil {
			return stats, fmt.Errorf("parse %s: %w", metaPath, err)
		}
		for _, item := range meta.StatStatusPairs {
			slug := strings.TrimSpace(item.Stat.Slug)
			if slug == "" {
				continue
			}
			paid := 0
			if item.PaidOnly {
				paid = 1
			}
			if _, err := stmtMetaProb.Exec(
				slug, item.Stat.FrontendID, strings.TrimSpace(item.Stat.Title),
				levelToDiff(item.Difficulty.Level), paid,
			); err != nil {
				return stats, err
			}
			stats.MetadataLoaded++
		}
	}

	// 2. Prepare CSV statements
	stmtCSVProb, err := tx.Prepare(`
		INSERT INTO problems (slug, title, difficulty)
		VALUES (?, ?, ?)
		ON CONFLICT(slug) DO NOTHING
	`)
	if err != nil {
		return stats, err
	}
	defer stmtCSVProb.Close()

	stmtTopic, err := tx.Prepare(`INSERT OR IGNORE INTO problem_topics (slug, topic) VALUES (?, ?)`)
	if err != nil {
		return stats, err
	}
	defer stmtTopic.Close()

	stmtAppear, err := tx.Prepare(`
		INSERT INTO company_appearances (slug, company, timeframe, frequency)
		VALUES (?, ?, ?, ?)
		ON CONFLICT(slug, company, timeframe) DO UPDATE SET frequency = excluded.frequency
	`)
	if err != nil {
		return stats, err
	}
	defer stmtAppear.Close()

	// 3. Walk company directories in the submodule
	entries, err := os.ReadDir(repoDir)
	if err != nil {
		return stats, fmt.Errorf("read repo dir %s: %w", repoDir, err)
	}

	for _, entry := range entries {
		if !entry.IsDir() || strings.HasPrefix(entry.Name(), ".") {
			continue
		}
		company := entry.Name()
		companyDir := filepath.Join(repoDir, company)
		files, err := os.ReadDir(companyDir)
		if err != nil {
			return stats, err
		}

		hasCSV := false
		for _, f := range files {
			if f.IsDir() || !strings.HasSuffix(strings.ToLower(f.Name()), ".csv") {
				continue
			}
			tf := parseTimeframe(f.Name())
			if tf == "" {
				continue
			}
			hasCSV = true
			stats.CSVFiles++

			n, err := ingestCSV(filepath.Join(companyDir, f.Name()), company, tf, stmtCSVProb, stmtTopic, stmtAppear)
			if err != nil {
				return stats, fmt.Errorf("%s/%s: %w", company, f.Name(), err)
			}
			stats.Appearances += n
		}
		if hasCSV {
			stats.Companies++
		}
	}

	if err := tx.Commit(); err != nil {
		return stats, err
	}
	stats.Duration = time.Since(start)
	return stats, nil
}

func ingestCSV(path, company, timeframe string, stmtProb, stmtTopic, stmtAppear *sql.Stmt) (int, error) {
	f, err := os.Open(path)
	if err != nil {
		return 0, err
	}
	defer f.Close()

	r := csv.NewReader(f)
	r.FieldsPerRecord = -1

	header, err := r.Read()
	if err != nil {
		if err == io.EOF {
			return 0, nil
		}
		return 0, err
	}

	idx := map[string]int{}
	for i, col := range header {
		idx[strings.ToLower(strings.TrimSpace(strings.TrimPrefix(col, "\ufeff")))] = i
	}
	iDiff, okDiff := idx["difficulty"]
	iTitle, okTitle := idx["title"]
	iFreq, okFreq := idx["frequency"]
	iLink, okLink := idx["link"]
	iTopics, okTopics := idx["topics"]
	if !okDiff || !okTitle || !okFreq || !okLink {
		return 0, fmt.Errorf("missing expected columns in header %v", header)
	}

	count := 0
	for {
		rec, err := r.Read()
		if err == io.EOF {
			break
		}
		if err != nil {
			return count, err
		}
		if len(rec) <= iLink {
			continue
		}

		slug := extractSlug(rec[iLink])
		if slug == "" {
			continue
		}
		title := strings.TrimSpace(rec[iTitle])
		diff := strings.ToUpper(strings.TrimSpace(rec[iDiff]))
		freq, _ := strconv.ParseFloat(strings.TrimSpace(rec[iFreq]), 64)

		if _, err := stmtProb.Exec(slug, title, diff); err != nil {
			return count, err
		}

		if okTopics && iTopics < len(rec) && rec[iTopics] != "" {
			for _, rawTopic := range strings.Split(rec[iTopics], ",") {
				if topic := strings.TrimSpace(rawTopic); topic != "" {
					if _, err := stmtTopic.Exec(slug, topic); err != nil {
						return count, err
					}
				}
			}
		}

		if _, err := stmtAppear.Exec(slug, company, timeframe, freq); err != nil {
			return count, err
		}
		count++
	}
	return count, nil
}

func extractSlug(rawLink string) string {
	u, err := url.Parse(strings.TrimSpace(rawLink))
	if err != nil {
		return ""
	}
	parts := strings.Split(strings.Trim(u.Path, "/"), "/")
	for i, p := range parts {
		if p == "problems" && i+1 < len(parts) {
			return strings.ToLower(parts[i+1])
		}
	}
	return ""
}

func parseTimeframe(filename string) string {
	lower := strings.ToLower(filename)
	switch {
	case strings.HasPrefix(lower, "1.") || strings.Contains(lower, "thirty"):
		return "30d"
	case strings.HasPrefix(lower, "2.") || strings.Contains(lower, "three"):
		return "3m"
	case strings.HasPrefix(lower, "4.") || strings.Contains(lower, "more"):
		return ">6m"
	case strings.HasPrefix(lower, "3.") || strings.Contains(lower, "six"):
		return "6m"
	case strings.HasPrefix(lower, "5.") || strings.Contains(lower, "all"):
		return "all"
	default:
		return ""
	}
}

func levelToDiff(level int) string {
	switch level {
	case 1:
		return "EASY"
	case 2:
		return "MEDIUM"
	case 3:
		return "HARD"
	default:
		return "UNKNOWN"
	}
}