# Study Workflow

How a problem moves from "not started" to a finished, benchmarked entry, and the
shared agent skills that automate each step. For the repo's hard rules (cell
layout, naming, tooling) see [AGENTS.md](../AGENTS.md); this is the process around
them.

## The per-problem loop

```
pick a problem ─► scaffold ─► solve ─► tests + timeits ─► sync tracker ─► (note)
                lc-new-problem        lc-tests-timeits   lc-progress-sync
```

1. **Pick** the next `⬜` problem from [PROGRESS.md](../PROGRESS.md), or re-drill a
   row under **Weak patterns**.
2. **Scaffold** — `lc-new-problem`: inserts the `## LC <num>` heading and approach
   cells into the right topic notebook (creating the notebook if the topic is new).
   Two placeholders and two TODO stubs (`a` and `b`) by default, each stub in its
   own cell.
3. **Solve** — write each approach as `lc_<num><letter>` in its own code cell,
   under its own time/space heading. A third approach is one more heading plus
   one more cell. For guided reasoning, use the
   [Socratic Algorithm Coach](../coach/socratic-algo-coach.md) following the
   [coaching guide](../coach/README.md).
4. **Tests + Timeit** — `lc-tests-timeits`: the standard registry
   (`fns_<num>` / `impls_<num>`) plus shared `tests_<num>` case table, and a
   short-vs-stress benchmark block (`%timeit` in Python, warmups plus
   `System.nanoTime()` in Java).
5. **Sync** — `lc-progress-sync`: ticks the pass column, flags `todo` stubs,
   recomputes Summary counts from the notebooks.
6. **Note** (optional) — if something is surprising (e.g. big-O vs real runtime),
   write `notes/lc-<num>-*.md` and link it from the heading.
   Keep per-problem coaching reflections in `coach/log/LC-<num>.md` and link them
   from the relevant tracker entry.

Re-run the notebook top-to-bottom afterward to repopulate outputs — Python
`%timeit` is a Jupyter magic and Java cells need JShell, so both only run inside
their notebook kernels.

A run-config cell near the top defines `RUN_TESTS` and `RUN_TIMEITS` (both `True`).
Every Tests cell obeys `RUN_TESTS`, every Timeit cell obeys `RUN_TIMEITS` — flip a
toggle and re-run to skip that whole category (e.g. re-run solutions without
sitting through the benchmarks).

## Skills

The canonical location is `.agents/skills/`. `.claude/skills` links to it for
Claude Code compatibility, so edits update one shared copy.

- **Codex:** invoke `$lc-new-problem`, `$lc-tests-timeits`, or `$lc-progress-sync`.
- **Claude Code:** invoke `/lc-new-problem`, `/lc-tests-timeits`, or `/lc-progress-sync`.
- **Other agents:** read the relevant `SKILL.md` and follow its instructions.

Notebook editing branches by agent: Claude Code uses `NotebookEdit` when
available; Codex and other agents use Python with `nbformat`. Claude also falls
back to `nbformat` if that tool is unavailable. See [AGENTS.md](../AGENTS.md#editing-notebooks)
for preservation and validation rules. Progress sync reads notebooks and edits
the Markdown tracker; it does not need a notebook editing tool.

| Skill | Does | Invoke when |
|-------|------|-------------|
| [`lc-new-problem`](../.agents/skills/lc-new-problem/SKILL.md) | Scaffolds heading + two approach cells; creates the topic notebook if needed; hands off to tests/timeits | starting a new LC question or a new topic |
| [`lc-tests-timeits`](../.agents/skills/lc-tests-timeits/SKILL.md) | Adds the standardized Tests and Timeit cells | a solution is added, or tests/benchmarks are asked for |
| [`lc-progress-sync`](../.agents/skills/lc-progress-sync/SKILL.md) | Reconciles PROGRESS.md against the notebooks | after adding problems, or to check the tracker hasn't drifted |

## The tracker

[PROGRESS.md](../PROGRESS.md) lists all 150 problems, grouped by topic, with
columns:

`LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note`

- **P1 / P2 / P3** — three passes over the whole set; `✅` when a worked solution
  exists for that pass, else `⬜`. Set objectively (by `lc-progress-sync`).
- **Solo?** — the user's honest signal for the latest attempt: `✅` unaided,
  `⚠️` needed a hint, `❌` looked up. Never auto-filled.
- **Pattern** — filled on solve, so repeated patterns become visible. When a
  pattern collects `⚠️`/`❌` rows, move it to **Weak patterns** and re-drill.

The source echobash PDF has 146 rows — it trims four 2-D DP problems (Distinct
Subsequences 115, Edit Distance 72, Burst Balloons 312, Regular Expression
Matching 10). Those are already added back, so the tracker covers the full 150.
Problems outside the 150 (e.g. LC 659) are tracked as a bonus alongside the
count, not inside the denominator.

## Topic → notebook naming

One notebook per topic at the repo root. Filename is the topic in Title Case with
`&` and `/` replaced by `and`, e.g. `Arrays & Hashing` → `Arrays and Hashing.ipynb`,
`Heap / Priority Queue` → `Heap and Priority Queue.ipynb`.
