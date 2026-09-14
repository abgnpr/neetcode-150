---
name: lc-tests-timeits
description: Finalize language-appropriate tests and add Timeit cells for implemented Python or Java LeetCode solutions. Use after a TODO scaffold is solved or when tests, timing, or benchmarks are requested.
---

# LC Tests + Timeit

Finalize correctness reporting and add short/stress benchmarks to an implemented
Python or Java LeetCode problem.

## Establish the language first

Language is required. If the current request does not explicitly choose
**Java** or **Python**, ask the user which one to use and wait before editing.
Do not infer it from the active notebook or prior turns.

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

- Build every Tests cell from two independent collections so approaches and
  cases grow separately:
  - a **registry** of named implementations (Python `fns_<num>`, Java
    `impls_<num>`) where adding an approach is **one line**;
  - a **shared case table** (`tests_<num>`) that every implementation is run
    against, so cases stay identical across approaches.
  Loop registry × cases. Never hardcode a single implementation name in the
  harness, and never hold cases in parallel arrays kept in index lockstep —
  both force a rewrite when the user adds an approach. The Timeit cell iterates
  the same registry, so it extends with no extra edit.
- Include every implemented approach and variant. Register an approach that is
  still unfinished too: a failing row is useful signal. Never write or complete
  a solution body to make a row pass — the user owns the solutions.
- When a scaffold already contains `### Tests`, update its existing test code
  cell in place; preserve useful cases and do not append a duplicate Tests
  heading or cell. Create Tests cells only when they are absent.
- Add `### Timeit` and its benchmark cell only when absent; update an existing
  benchmark cell in place rather than duplicating it.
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
  Build stress inputs so no approach can early-exit, and comment why.
- Remove debug output from solution cells before adding the harness.
- Set the Tests and Timeit code-cell metadata to `collapsed: true` and
  `jupyter.source_hidden: true` so they open collapsed in compatible notebook
  frontends.

## Notebook editing

Follow `AGENTS.md`. Codex and other agents use `nbformat` through `uv run`;
preserve cell IDs, metadata, order, and unrelated outputs, validate before
writing, and clear stale outputs only on changed code cells.

## Progress

Do not edit `PROGRESS.md` in this skill. After tests and benchmarks are ready,
use `lc-progress-sync` to reconcile the shared pass entry across languages.
