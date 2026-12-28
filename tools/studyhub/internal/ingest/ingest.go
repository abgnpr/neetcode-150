package ingest

import (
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

func ingestCSV(path, company, timeframe string, stmtProb, stmtTopic, stmtAppear interface{ Exec(...any) (interface{ RowsAffected() (int64, error) }, error) }) (int, error) {
	// Unused helper signature avoided below; use *sql.Stmt directly
	return 0, nil
}

