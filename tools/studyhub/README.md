# StudyHub

A local-first, single-binary Go CLI and REST API built on top of [`liquidslr/leetcode-company-wise-problems`](https://github.com/liquidslr/leetcode-company-wise-problems). It ingests company-tagged LeetCode CSVs into a normalized SQLite database, joins them with canonical LeetCode problem numbers, and exposes fast terminal lookups plus an extendable HTTP API for building a custom study UI.

---

## Architecture

```text
neetcode-150/
├── studyhub                              # Root wrapper script (auto-builds & orchestrates workflows)
├── bin/studyhub                          # Compiled Go binary (gitignored)
├── study.db                              # Local SQLite database (gitignored)
├── data/
│   ├── leetcode-company-wise-problems/   # Read-only Git submodule of company CSVs
│   └── lc_metadata.json                  # Cached LeetCode ID <-> slug mapping (gitignored)
└── tools/studyhub/
    ├── go.mod
    ├── main.go                           # CLI entrypoint
    └── internal/
        ├── db/db.go                      # SQLite schema, WAL setup, and query methods
        ├── ingest/ingest.go              # Metadata fetcher & CSV bulk loader
        └── server/server.go              # REST API with local CORS
```

**Design choices:**
* **Zero CGO:** Uses `modernc.org/sqlite` so builds stay fast and portable without a C toolchain.
* **Submodule isolation:** `data/leetcode-company-wise-problems` is strictly read-only. Re-running `ingest` refreshes `company_appearances` inside a single transaction while preserving your personal `user_progress` table.
* **LC Number Mapping:** Because upstream CSVs omit numeric problem IDs, `sync-meta` caches LeetCode's public problem catalog (`data/lc_metadata.json`) and joins rows deterministically via the URL slug.
* **Noise dropped:** Columns like `Acceptance Rate` are intentionally ignored during ingestion.

---

## Quick Start

Run all commands from the root of the `neetcode-150` repository using the `./studyhub` wrapper script.

```bash
# First-time setup: init submodule, compile binary, fetch LC metadata, build study.db
./studyhub init
```

Verify with an instant lookup:

```bash
./studyhub 153
```

---

## Daily Usage

| Command | Description |
| :--- | :--- |
| `./studyhub 153` | Quick lookup for LC #153 across all timeframes (`all`). |
| `./studyhub lookup -tf 6m 153` | Companies that asked LC #153 in the last 6 months. |
| `./studyhub lookup -tf "" two-sum` | Lookup by slug across every time bucket. |
| `./studyhub serve` | Start the local REST API on `http://localhost:8080`. |
| `./studyhub serve -addr :9090` | Start the API on a custom port. |
| `./studyhub update` | Pull latest submodule CSVs, refresh LC metadata, and re-ingest `study.db`. |
| `./studyhub build` | Force-recompile `bin/studyhub`. |

### Valid Timeframe Values (`-tf` / `timeframe`)

| Value | Source CSV Bucket |
| :--- | :--- |
| `30d` | `1. Thirty Days.csv` |
| `3m` | `2. Three Months.csv` |
| `6m` | `3. Six Months.csv` |
| `>6m` | `4. More Than Six Months.csv` |
| `all` | `5. All.csv` |

---

## SQLite Schema

| Table | Primary Key | Notes |
| :--- | :--- | :--- |
| `problems` | `slug` | Stores `lc_id` (unique), `title`, `difficulty`, `is_premium`. |
| `problem_topics` | `(slug, topic)` | Normalized topic tags, indexed on `topic`. |
| `company_appearances` | `(slug, company, timeframe)` | Stores `frequency`; indexed for both LC# lookups and company prep lists. |
| `user_progress` | `slug` | Stores `status`, `confidence`, `solution_path`, `notes`, `updated_at`. Never wiped on re-ingest. |

---

## REST API Reference

Start the server with `./studyhub serve` (CORS is open for local frontend development).

### 1. Problem Lookup (by LC# or slug)
`GET /api/problems/{key}?timeframe=6m`

```bash
curl "http://localhost:8080/api/problems/153?timeframe=6m"
```

Returns problem metadata, normalized topics, personal progress, and sorted company appearances. Omit `timeframe` to return all buckets.

### 2. Multi-Filter Search
`GET /api/search`

Query parameters (all optional and combinable):
* `q` — matches LC number (exact), title, or slug substring
* `company` — exact company folder name (e.g. `Amazon`, `Google`)
* `timeframe` — used alongside `company` (defaults to `all`)
* `difficulty` — `EASY`, `MEDIUM`, or `HARD`
* `topic` — e.g. `Binary Search`, `Dynamic Programming`
* `status` — `todo`, `solved`, `review`, etc.
* `limit` / `offset` — pagination (default limit `50`, max `200`)

```bash
curl "http://localhost:8080/api/search?company=Amazon&timeframe=3m&difficulty=MEDIUM&topic=Binary%20Search"
```

### 3. Company Directory
`GET /api/companies?timeframe=all`

Returns all companies ordered by problem count for the selected timeframe.

### 4. Save Study Progress
`PUT /api/progress/{slug}`

```bash
curl -X PUT http://localhost:8080/api/progress/find-minimum-in-rotated-sorted-array \
  -H "Content-Type: application/json" \
  -d '{
    "status": "solved",
    "confidence": 4,
    "solution_path": "notebooks/Binary Search.java.ipynb",
    "notes": "Compare mid against right pointer to locate inflection point."
  }'
```

---

## Extending StudyHub

* **Embedding a Web UI:** Build a Vite/React frontend under `tools/studyhub/web/`, embed `web/dist` via Go's `//go:embed`, and mount it on `/` in `server.go` so `./studyhub serve` serves both the UI and API from a single binary.
* **Notebook Auto-Sync:** Add a scanner subcommand that parses `notebooks/*.ipynb` for LC problem headers and upserts `status = 'solved'` and `solution_path` into `user_progress`.
* **Custom Lists:** Add a `study_lists(list_name, category, slug)` table in `db.go` to filter company problems by NeetCode 150 or custom topic tracks.