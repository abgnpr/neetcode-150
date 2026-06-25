# AGENTS.md

Guidance for AI agents working in the **neetcode-150** repo.

## What this repo is

NeetCode 150 solutions as Jupyter notebooks, one notebook per topic (e.g.
`Arrays and Hashing.ipynb`). Each problem shows several approaches with
complexity analysis, correctness tests, and `%timeit` benchmarks. The goal is
study and comparison, not a shippable library — readability and the consistency
of the per-question layout matter more than cleverness.

## Per-question layout (must match exactly)

```
## LC <num>          markdown — title, optional link to a notes/ write-up
### a. <Approach>: time $O(...)$; space $O(...)$
<solution cell — fn named lc_<num>a>
### b. <Approach>: ...
<solution cell(s) — variants lc_<num>b_i, lc_<num>b_ii, ...>
### c. <Approach>: ...
<solution cell>
### Tests
<tests cell>
### Timeit
<timeit cell>
```

- Approach headings, `### Tests`, and `### Timeit` are always `###`.
- Solution functions are named `lc_<num><letter>` (variants: `_i`, `_ii`, ...).
- No debug `print()` calls left in solution cells.

## Tests and Timeit

Each notebook has a run-config cell after the imports defining `RUN_TESTS` and
`RUN_TIMEITS` (both default `True`). Every Tests cell is gated on `RUN_TESTS` and
every Timeit cell on `RUN_TIMEITS`, so the two categories can be skipped
notebook-wide by flipping a toggle and re-running. `fns_<num>`/`tests_<num>` and
the input vars stay outside the guard (the Timeit cell reuses `fns_<num>`).

These two cells are standardized and automated by the **`lc-tests-timeits`**
skill in `.claude/skills/`. Invoke it when adding a new solution or when asked
for tests/benchmarks. In short:

- Tests: a `fns_<num>` list of every variant, a `tests_<num>` list of
  `(inputs..., expected)` with a comment per case; loop fns × cases, **report**
  each result (`try`/`except`, print ✅ PASS / ❌ FAIL / 💥 ERROR) and end with a
  per-function `Summary: N passed, M failed`. Never `assert` — a wrong answer or
  exception is reported, not raised, so one buggy variant can't hide the others.
  Normalize before comparing when multiple answers are valid
  (e.g. `tuple(sorted(...))` for index pairs).
- Timeit: define a short input and a large/stress input, then `%timeit` each
  function on both. Cap stress size so O(n^2) solutions don't hang (~n=1000,
  answer at the worst-case position).
- Cover edge cases: empty, single element, duplicates, negatives/zeros,
  no-solution, mismatched lengths, all-same.

## Editing notebooks

- Use the NotebookEdit tool, not raw JSON edits.
- Solution cells must execute before their Tests/Timeit cells; preserve order.
- `%timeit` is a Jupyter magic — those cells run only inside the notebook, not
  via plain `python`.
- After restructuring cells, the user re-runs the notebook to repopulate
  outputs; mention that rather than assuming outputs are current.

## Notes

When a problem surfaces something interesting (e.g. big-O vs real runtime),
write it up in `notes/` and link it from the `## LC <num>` heading. Example:
`notes/lc-242-big-o-vs-reality.md`.

## Environment

- `uv` project, Python 3.12+. `uv sync` to set up. Dependency: `ipykernel`.
- Communication style for this user lives in the global Claude config: terse,
  short sentences, no preamble.
