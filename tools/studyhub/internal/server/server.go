package server

import (
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"strings"

	"studyhub/internal/db"
)

func NewHandler(store *db.Store) http.Handler {
	mux := http.NewServeMux()

	// Lookup by LC number (e.g. /api/problems/153) or slug (/api/problems/two-sum)
	// Optional filter: ?timeframe=6m (30d, 3m, 6m, >6m, all)
	mux.HandleFunc("GET /api/problems/{key}", func(w http.ResponseWriter, r *http.Request) {
		key := strings.TrimSpace(r.PathValue("key"))
		tf := r.URL.Query().Get("timeframe")

		var detail *db.ProblemDetail
		var err error
		if id, parseErr := strconv.Atoi(key); parseErr == nil {
			detail, err = store.GetProblem(&id, "", tf)
		} else {
			detail, err = store.GetProblem(nil, strings.ToLower(key), tf)
		}

		if errors.Is(err, sql.ErrNoRows) {
			writeJSON(w, http.StatusNotFound, map[string]string{"error": "problem not found"})
			return
		}
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, detail)
	})

	// Multi-filter search for building rich study tables
	mux.HandleFunc("GET /api/search", func(w http.ResponseWriter, r *http.Request) {
		q := r.URL.Query()
		limit, _ := strconv.Atoi(q.Get("limit"))
		offset, _ := strconv.Atoi(q.Get("offset"))

		rows, err := store.Search(db.SearchFilter{
			Query:      q.Get("q"),
			Company:    q.Get("company"),
			Timeframe:  q.Get("timeframe"),
			Difficulty: q.Get("difficulty"),
			Topic:      q.Get("topic"),
			Status:     q.Get("status"),
			Limit:      limit,
			Offset:     offset,
		})
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, rows)
	})

	// List all companies with problem counts
	mux.HandleFunc("GET /api/companies", func(w http.ResponseWriter, r *http.Request) {
		companies, err := store.ListCompanies(r.URL.Query().Get("timeframe"))
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, companies)
	})

	// Update study progress / notes for a problem
	mux.HandleFunc("PUT /api/progress/{slug}", func(w http.ResponseWriter, r *http.Request) {
		slug := strings.ToLower(strings.TrimSpace(r.PathValue("slug")))
		var p db.Progress
		if err := json.NewDecoder(r.Body).Decode(&p); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid json"})
			return
		}
		if p.Status == "" {
			p.Status = "todo"
		}
		if err := store.UpsertProgress(slug, p); err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]string{"status": "saved"})
	})

	return withCORS(mux)
}

func withCORS(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
		w.Header().Set("Access-Control-Allow-Headers", "Content-Type")
		if r.Method == http.MethodOptions {
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}