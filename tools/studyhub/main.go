package main

import (
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"text/tabwriter"

	"studyhub/internal/db"
	"studyhub/internal/ingest"
	"studyhub/internal/server"
)

func main() {
	if len(os.Args) < 2 {
		usage()
		os.Exit(1)
	}

	sub := os.Args[1]
	args := os.Args[2:]

	switch sub {
	case "sync-meta":
		fs := flag.NewFlagSet("sync-meta", flag.ExitOnError)
		metaPath := fs.String("meta", "data/lc_metadata.json", "output path for LeetCode metadata JSON")
		_ = fs.Parse(args)

		log.Printf("Fetching LeetCode metadata -> %s", *metaPath)
		if err := ingest.SyncMetadata(*metaPath); err != nil {
			log.Fatal(err)
		}
		log.Println("Done.")

	case "ingest":
		fs := flag.NewFlagSet("ingest", flag.ExitOnError)
		dbPath := fs.String("db", "study.db", "SQLite database path")
		repoDir := fs.String("repo", "data/leetcode-company-wise-problems", "submodule directory")
		metaPath := fs.String("meta", "data/lc_metadata.json", "LeetCode metadata JSON path")
		_ = fs.Parse(args)

		store, err := db.Open(*dbPath)
		if err != nil {
			log.Fatal(err)
		}
		defer store.Close()

		stats, err := ingest.Run(store, *repoDir, *metaPath)
		if err != nil {
			log.Fatal(err)
		}
		log.Printf("Ingested %d metadata problems, %d companies (%d CSVs, %d appearances) in %s",
			stats.MetadataLoaded, stats.Companies, stats.CSVFiles, stats.Appearances, stats.Duration.Round(1e6))

	case "lookup":
		fs := flag.NewFlagSet("lookup", flag.ExitOnError)
		dbPath := fs.String("db", "study.db", "SQLite database path")
		tf := fs.String("tf", "all", "timeframe filter (30d, 3m, 6m, >6m, all, or empty for all buckets)")
		_ = fs.Parse(args)

		if fs.NArg() < 1 {
			log.Fatal("usage: studyhub lookup [-tf 6m] <lc_number_or_slug>")
		}
		key := fs.Arg(0)

		store, err := db.Open(*dbPath)
		if err != nil {
			log.Fatal(err)
		}
		defer store.Close()

		var detail *db.ProblemDetail
		if id, err := strconv.Atoi(key); err == nil {
			detail, err = store.GetProblem(&id, "", *tf)
			if err != nil {
				log.Fatal(err)
			}
		} else {
			detail, err = store.GetProblem(nil, key, *tf)
			if err != nil {
				log.Fatal(err)
			}
		}

		idStr := "?"
		if detail.LCID != nil {
			idStr = strconv.Itoa(*detail.LCID)
		}
		fmt.Printf("#%s %s [%s] (%d matches in tf=%q)\n", idStr, detail.Title, detail.Difficulty, len(detail.Appearances), *tf)
		fmt.Printf("Link: https://leetcode.com/problems/%s/\n\n", detail.Slug)

		tw := tabwriter.NewWriter(os.Stdout, 0, 0, 2, ' ', 0)
		fmt.Fprintln(tw, "COMPANY\tTIMEFRAME\tFREQUENCY")
		for _, a := range detail.Appearances {
			fmt.Fprintf(tw, "%s\t%s\t%.1f\n", a.Company, a.Timeframe, a.Frequency)
		}
		_ = tw.Flush()

	case "serve":
		fs := flag.NewFlagSet("serve", flag.ExitOnError)
		dbPath := fs.String("db", "study.db", "SQLite database path")
		addr := fs.String("addr", ":8080", "listen address")
		_ = fs.Parse(args)

		store, err := db.Open(*dbPath)
		if err != nil {
			log.Fatal(err)
		}
		defer store.Close()

		log.Printf("StudyHub API listening on http://localhost%s", *addr)
		log.Fatal(http.ListenAndServe(*addr, server.NewHandler(store)))

	default:
		usage()
		os.Exit(1)
	}
}

func usage() {
	fmt.Println("Usage: studyhub <sync-meta|ingest|lookup|serve> [flags]")
}