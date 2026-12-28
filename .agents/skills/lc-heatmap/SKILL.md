---
name: lc-heatmap
description: Refresh or regenerate the interactive offline HTML LeetCode activity heatmap in analysis/leetcode-heatmap.html from git history, topic notebooks, PROGRESS.md, and data/lc_metadata.json. Use when asked to update, refresh, rebuild, or regenerate the solve heatmap.
---

# LC Activity Heatmap

Regenerates `analysis/leetcode-heatmap.html` directly from the repository's git
history and current notebooks via a self-contained Python generator script (no
external packages or network access required).

## Command

Run from the repo root with `uv`:

```bash
uv run python .agents/skills/lc-heatmap/scripts/generate_heatmap.py
```

Useful flags:

- `--no-uncommitted` — include only committed solves (ignore working-tree changes)
- `--dry-run` — print the extracted problem table without writing the HTML file
- `--output <path>` — write to an alternate path instead of `analysis/leetcode-heatmap.html`
- `--today YYYY-MM-DD` — override the date assigned to uncommitted working-tree solves

## How dates and status are determined

1. Walks `git log --reverse` across every `*.ipynb` file (handling renames,
   moves, and notebook splits).
2. Parses each notebook by `## LC <num>` headings, ignores `### Tests` and
   `### Timeit` sections, and skips TODO/WIP stubs (`UnsupportedOperationException("TODO")`,
   `NotImplementedError`, `pass`/`...`, `generated: todo`, comments-only bodies,
   or trivial single-line constant returns).
3. Records the **first commit date** with a real solution per LC number so
   later ports (e.g. Python → Java) preserve the original solve date and list
   all solved languages. Subsequent edits/ports are noted in the **Notes**
   column.
4. Compares `notebooks/*.ipynb` on disk against `HEAD` to surface uncommitted
   solves tagged with today's date and a dashed amber outline (toggleable in the
   HTML UI).
5. Enriches titles and difficulties from `data/lc_metadata.json` when present
   (falling back to notebook headings and `PROGRESS.md`), and pulls topics from
   `PROGRESS.md` (marking problems outside the NeetCode 150 tables as
   `(Bonus)`).

## Workflow

1. Run the generator script (with `--dry-run` first only if the user wants to
   preview).
2. Report the printed summary: total solved (committed vs uncommitted), active
   days, any newly detected or uncommitted problems, and excluded TODO-only
   stubs.
3. Remind the user that commit dates are upper bounds for batched commits and
   that `analysis/leetcode-heatmap.html` opens offline in any browser.

## Guardrails

- Do not hand-edit `analysis/leetcode-heatmap.html`; always regenerate it with
  `scripts/generate_heatmap.py`.
- Do not modify notebooks or `PROGRESS.md` as part of refreshing the heatmap.
- If a problem looks misclassified (for example, an unusual stub or a non-`LC`
  heading), fix the detection heuristic in `scripts/generate_heatmap.py` rather
  than patching the generated HTML.
