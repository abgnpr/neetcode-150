---
name: lc-tests-timeits
description: Add language-appropriate Tests and Timeit cells for Python or Java LeetCode solutions in neetcode-150 notebooks. Use whenever a solution is added or the user requests tests, timing, or benchmarks.
---

# LC Tests + Timeit

Add consistent correctness reporting and short/stress benchmarks to a Python or
Java LeetCode problem.

## Establish the language first

Language is required. If the current request does not explicitly choose
**Java** or **Python**, ask the user which one to use and wait before editing.
Do not infer it from the active notebook or prior turns. When invoked by
`lc-new-problem`, reuse its selected language without asking again.

Read exactly one implementation reference after selection:

- Python: [references/python.md](references/python.md)
- Java: [references/java.md](references/java.md)

## Shared layout and behavior

Every problem keeps this order:

```text
## LC <num>
### a. <Approach>
- Time: $O(...)$
- Space: $O(...)$
<solution>
### Tests
<reported tests>
### Timeit
<short and stress benchmarks>
```

- Include every implemented approach and variant.
- Report each pass, failure, and exception; never stop the suite with an
  assertion.
- Print a per-implementation `Summary: N passed, M failed`.
- Cover relevant edges: empty, singleton, duplicates, negative/zero values,
  no solution, mismatched lengths, all-same values, and bounds.
- Normalize before comparing when multiple answers are valid.
- Keep test/function collections and benchmark inputs outside run guards.
- Default `RUN_TESTS` and `RUN_TIMEITS` to enabled in the notebook-wide config.
- Use tiny and large/stress inputs. Keep stress around `n=1000` when a
  quadratic approach exists, with the answer at the worst-case position.
- Remove debug output from solution cells before adding the harness.

## Notebook editing

Follow `AGENTS.md`. Codex and other agents use `nbformat` through `uv run`;
preserve cell IDs, metadata, order, and unrelated outputs, validate before
writing, and clear stale outputs only on changed code cells.

## Progress

Update the existing `PROGRESS.md` row after adding a worked solution and Tests.
A Python and Java implementation of the same LC problem share one pass entry;
do not increment the summary twice. Preserve **Solo?** exactly as entered by the
user.
