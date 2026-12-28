package db

import (
	"database/sql"
	"fmt"
	"strings"

	_ "modernc.org/sqlite"
)

type Store struct {
	Conn *sql.DB
}

type Problem struct {
	Slug       string   `json:"slug"`
	LCID       *int     `json:"lc_id"`
	Title      string   `json:"title"`
	Difficulty string   `json:"difficulty"`
	IsPremium  bool     `json:"is_premium"`
	Topics     []string `json:"topics"`
}

type Appearance struct {
	Company   string  `json:"company"`
	Timeframe string  `json:"timeframe"`
	Frequency float64 `json:"frequency"`
}

type Progress struct {
	Status       string `json:"status"`
	Confidence   int    `json:"confidence"`
	SolutionPath string `json:"solution_path"`
	Notes        string `json:"notes"`
	UpdatedAt    string `json:"updated_at,omitempty"`
}

type ProblemDetail struct {
	Problem
	Progress    Progress     `json:"progress"`
	Appearances []Appearance `json:"appearances"`
}

type CompanySummary struct {
	Company      string `json:"company"`
	ProblemCount int    `json:"problem_count"`
}

type SearchFilter struct {
	Query      string
	Company    string
	Timeframe  string
	Difficulty string
	Topic      string
	Status     string
	Limit      int
	Offset     int
}

type SearchRow struct {
	Problem
	Frequency float64 `json:"frequency,omitempty"`
	Status    string  `json:"status"`
}

func Open(path string) (*Store, error) {
	conn, err := sql.Open("sqlite", path)
	if err != nil {
		return nil, err
	}
	conn.SetMaxOpenConns(1) // avoids SQLITE_BUSY on local single-user writes

	pragmas := []string{
		"PRAGMA journal_mode = WAL;",
		"PRAGMA synchronous = NORMAL;",
		"PRAGMA foreign_keys = ON;",
	}
	for _, p := range pragmas {
		if _, err := conn.Exec(p); err != nil {
			conn.Close()
			return nil, fmt.Errorf("exec %s: %w", p, err)
		}
	}

	if err := migrate(conn); err != nil {
		conn.Close()
		return nil, err
	}
	return &Store{Conn: conn}, nil
}

func (s *Store) Close() error { return s.Conn.Close() }

func migrate(conn *sql.DB) error {
	const schema = `
	CREATE TABLE IF NOT EXISTS problems (
		slug       TEXT PRIMARY KEY,
		lc_id      INTEGER UNIQUE,
		title      TEXT NOT NULL,
		difficulty TEXT NOT NULL,
		is_premium INTEGER NOT NULL DEFAULT 0
	);

	CREATE TABLE IF NOT EXISTS problem_topics (
		slug  TEXT NOT NULL,
		topic TEXT NOT NULL,
		PRIMARY KEY (slug, topic),
		FOREIGN KEY (slug) REFERENCES problems(slug) ON DELETE CASCADE
	);

	CREATE TABLE IF NOT EXISTS company_appearances (
		slug      TEXT NOT NULL,
		company   TEXT NOT NULL,
		timeframe TEXT NOT NULL,
		frequency REAL NOT NULL,
		PRIMARY KEY (slug, company, timeframe),
		FOREIGN KEY (slug) REFERENCES problems(slug) ON DELETE CASCADE
	);

	CREATE TABLE IF NOT EXISTS user_progress (
		slug          TEXT PRIMARY KEY,
		status        TEXT NOT NULL DEFAULT 'todo',
		confidence    INTEGER NOT NULL DEFAULT 0,
		solution_path TEXT NOT NULL DEFAULT '',
		notes         TEXT NOT NULL DEFAULT '',
		updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
		FOREIGN KEY (slug) REFERENCES problems(slug) ON DELETE CASCADE
	);

	CREATE INDEX IF NOT EXISTS idx_ca_slug ON company_appearances(slug);
	CREATE INDEX IF NOT EXISTS idx_ca_company_tf_freq ON company_appearances(company, timeframe, frequency DESC);
	CREATE INDEX IF NOT EXISTS idx_pt_topic ON problem_topics(topic);
	`
	_, err := conn.Exec(schema)
	return err
}

func (s *Store) GetProblem(lcID *int, slug string, timeframe string) (*ProblemDetail, error) {
	var row *sql.Row
	if lcID != nil {
		row = s.Conn.QueryRow(
			`SELECT slug, lc_id, title, difficulty, is_premium FROM problems WHERE lc_id = ?`, *lcID,
		)
	} else {
		row = s.Conn.QueryRow(
			`SELECT slug, lc_id, title, difficulty, is_premium FROM problems WHERE slug = ?`, slug,
		)
	}

	var d ProblemDetail
	var nullID sql.NullInt64
	var paid int
	if err := row.Scan(&d.Slug, &nullID, &d.Title, &d.Difficulty, &paid); err != nil {
		return nil, err
	}
	if nullID.Valid {
		v := int(nullID.Int64)
		d.LCID = &v
	}
	d.IsPremium = paid == 1

	// Topics
	tRows, err := s.Conn.Query(`SELECT topic FROM problem_topics WHERE slug = ? ORDER BY topic`, d.Slug)
	if err != nil {
		return nil, err
	}
	defer tRows.Close()
	d.Topics = []string{}
	for tRows.Next() {
		var t string
		if err := tRows.Scan(&t); err != nil {
			return nil, err
		}
		d.Topics = append(d.Topics, t)
	}

	// Progress
	d.Progress = Progress{Status: "todo"}
	_ = s.Conn.QueryRow(
		`SELECT status, confidence, solution_path, notes, updated_at FROM user_progress WHERE slug = ?`, d.Slug,
	).Scan(&d.Progress.Status, &d.Progress.Confidence, &d.Progress.SolutionPath, &d.Progress.Notes, &d.Progress.UpdatedAt)

	// Company appearances
	q := `SELECT company, timeframe, frequency FROM company_appearances WHERE slug = ?`
	args := []any{d.Slug}
	if timeframe != "" {
		q += ` AND timeframe = ?`
		args = append(args, timeframe)
	}
	q += ` ORDER BY frequency DESC, company ASC`

	cRows, err := s.Conn.Query(q, args...)
	if err != nil {
		return nil, err
	}
	defer cRows.Close()
	d.Appearances = []Appearance{}
	for cRows.Next() {
		var a Appearance
		if err := cRows.Scan(&a.Company, &a.Timeframe, &a.Frequency); err != nil {
			return nil, err
		}
		d.Appearances = append(d.Appearances, a)
	}

	return &d, nil
}

func (s *Store) Search(f SearchFilter) ([]SearchRow, error) {
	if f.Limit <= 0 || f.Limit > 200 {
		f.Limit = 50
	}

	var joins []string
	var where []string
	var args []any
	freqExpr := "0.0"
	orderBy := "p.lc_id ASC"

	if f.Company != "" {
		tf := f.Timeframe
		if tf == "" {
			tf = "all"
		}
		joins = append(joins, `INNER JOIN company_appearances ca ON ca.slug = p.slug AND ca.company = ? AND ca.timeframe = ?`)
		args = append(args, f.Company, tf)
		freqExpr = "ca.frequency"
		orderBy = "ca.frequency DESC, p.lc_id ASC"
	}

	if f.Topic != "" {
		joins = append(joins, `INNER JOIN problem_topics pt ON pt.slug = p.slug AND LOWER(pt.topic) = LOWER(?)`)
		args = append(args, f.Topic)
	}

	joins = append(joins, `LEFT JOIN user_progress up ON up.slug = p.slug`)

	if f.Query != "" {
		where = append(where, `(LOWER(p.title) LIKE LOWER(?) OR LOWER(p.slug) LIKE LOWER(?) OR CAST(p.lc_id AS TEXT) = ?)`)
		like := "%" + f.Query + "%"
		args = append(args, like, like, f.Query)
	}
	if f.Difficulty != "" {
		where = append(where, `UPPER(p.difficulty) = UPPER(?)`)
		args = append(args, f.Difficulty)
	}
	if f.Status != "" {
		where = append(where, `COALESCE(up.status, 'todo') = ?`)
		args = append(args, f.Status)
	}

	sqlStr := fmt.Sprintf(
		`SELECT p.slug, p.lc_id, p.title, p.difficulty, p.is_premium, %s, COALESCE(up.status, 'todo')
		 FROM problems p %s`,
		freqExpr, strings.Join(joins, " "),
	)
	if len(where) > 0 {
		sqlStr += " WHERE " + strings.Join(where, " AND ")
	}
	sqlStr += fmt.Sprintf(" ORDER BY %s LIMIT ? OFFSET ?", orderBy)
	args = append(args, f.Limit, f.Offset)

	rows, err := s.Conn.Query(sqlStr, args...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	res := []SearchRow{}
	for rows.Next() {
		var r SearchRow
		var nullID sql.NullInt64
		var paid int
		if err := rows.Scan(&r.Slug, &nullID, &r.Title, &r.Difficulty, &paid, &r.Frequency, &r.Status); err != nil {
			return nil, err
		}
		if nullID.Valid {
			v := int(nullID.Int64)
			r.LCID = &v
		}
		r.IsPremium = paid == 1
		res = append(res, r)
	}
	return res, nil
}

func (s *Store) ListCompanies(timeframe string) ([]CompanySummary, error) {
	if timeframe == "" {
		timeframe = "all"
	}
	rows, err := s.Conn.Query(`
		SELECT company, COUNT(*) as cnt
		FROM company_appearances
		WHERE timeframe = ?
		GROUP BY company
		ORDER BY cnt DESC, company ASC`, timeframe)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	out := []CompanySummary{}
	for rows.Next() {
		var c CompanySummary
		if err := rows.Scan(&c.Company, &c.ProblemCount); err != nil {
			return nil, err
		}
		out = append(out, c)
	}
	return out, nil
}

func (s *Store) UpsertProgress(slug string, p Progress) error {
	_, err := s.Conn.Exec(`
		INSERT INTO user_progress (slug, status, confidence, solution_path, notes, updated_at)
		VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
		ON CONFLICT(slug) DO UPDATE SET
			status = excluded.status,
			confidence = excluded.confidence,
			solution_path = excluded.solution_path,
			notes = excluded.notes,
			updated_at = CURRENT_TIMESTAMP`,
		slug, p.Status, p.Confidence, p.SolutionPath, p.Notes,
	)
	return err
}

