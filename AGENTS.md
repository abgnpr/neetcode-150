# AGENTS.md

Guidance for AI agents working in the **neetcode-150** repo.

## What this repo is

NeetCode 150 solutions as Python and Java Jupyter notebooks under `notebooks/`,
one notebook per topic and language (e.g. `Arrays and Hashing.ipynb` and
`Arrays and Hashing.java.ipynb`). Each problem shows several approaches with
complexity analysis, correctness tests, and benchmarks. The goal is study and
comparison, not a shippable library — readability and consistency matter more
than cleverness.

## Per-question layout (must match exactly)

```
## LC <num>          markdown — title, optional link to a notes/ write-up
### a. <Approach>
- Time: $O(...)$
- Space: $O(...)$
<solution cell — function/method named lc_<num>a>
### b. <Approach>
- Time: $O(...)$
- Space: $O(...)$
<solution cell — lc_<num>b; a variant gets its own cell: lc_<num>b_i, lc_<num>b_ii, ...>
### c. <Approach>
- Time: $O(...)$
- Space: $O(...)$
<solution cell>
### Tests
<tests cell>
### Timeit
<timeit cell>
```

- Each approach uses one Markdown cell: a `###` heading followed by `- Time:`
  and `- Space:` complexity bullets. `### Tests` and `### Timeit` are also
  always `###`.
- **One approach per code cell**, as a top-level function/method, directly after
  that approach's `###` heading. Never collect several approaches into a single
  cell, and in Java never wrap them in a `class LC_<num>` — a wrapper stops
  approaches being run or edited independently and forces each to be labelled by
  an in-cell comment instead of its own heading. The only exception is a problem
  whose API genuinely requires a stateful class (e.g. `LRUCache`); there the
  registry uses `LC_<num>::lc_<num>a` instead of a lambda.
- Do not restructure a user's solution cells to suit a harness or a preferred
  style. If they diverge from this layout, say so and let the user decide.
- Python functions and Java JShell methods are named `lc_<num><letter>`
  (variants: `_i`, `_ii`, ...).
- No debug `print()`/`System.out.println()` calls left in solution cells.

## Tests and Timeit

Each notebook has a run-config cell after the imports defining `RUN_TESTS` and
`RUN_TIMEITS` (both enabled by default: Python `True`, Java `true`). Every Tests
and Timeit cell uses those guards. Function/test collections and benchmark
inputs stay outside the guards so later cells can reuse them.

These two cells are standardized and automated by the **`lc-tests-timeits`**
skill in `.agents/skills/`. Invoke it when adding a new solution or when asked
for tests/benchmarks. **`lc-new-problem`** emits the same Tests shape for a
scaffold — two TODO stubs (`a` and `b`) in their own cells by default — so
solving a stub never requires restructuring the harness. In short:

- Tests: build from two independent collections — a **registry** of named
  implementations (Python `fns_<num>`, Java `impls_<num>`), where adding an
  approach is one line, and a **shared case table** (`tests_<num>`) every
  implementation runs against. Loop registry × cases, **report** ✅ PASS /
  ❌ FAIL / 💥 ERROR, and end with `Summary: N passed, M failed`. Never assert.
  Never hardcode one implementation name in the harness or keep cases in
  parallel index-locked arrays. Normalize multi-answer outputs; use content
  equality for Java arrays.
- Timeit: iterate the same registry so benchmarks extend with no extra edit.
  Define short and large/stress inputs. Python uses `%timeit`; Java uses
  warmups plus `System.nanoTime()` because IJava does not provide IPython's
  timing magic. Cap stress size so quadratic solutions do not hang (~n=1000,
  answer at the worst-case position).
- Cover edge cases: empty, single element, duplicates, negatives/zeros,
  no-solution, mismatched lengths, all-same.

## Editing notebooks

- Choose the notebook editing method by agent:
  - **Claude Code:** use `NotebookEdit` for cell edits when available; otherwise
    use the `nbformat` branch below.
  - **Codex:** use Python with `nbformat` to read, edit, and write notebook cells.
  - **Other agents:** also use Python with `nbformat`.
- For the `nbformat` branch, use `nbformat.read(path, as_version=4)`, modify only
  the intended cells, call `nbformat.validate(nb)`, then write with
  `nbformat.write(nb, path)`. Create new cells with `nbformat.v4` constructors.
  If unavailable in the environment, run the script with
  `uv run --with nbformat python <script.py>`.
- Preserve existing cell IDs, metadata, order, and unrelated outputs. Clear
  stale outputs and execution counts on code cells whose source you change.
  Review the diff for unrelated changes. Do not manually edit notebook JSON.
- Solution cells must execute before their Tests/Timeit cells; preserve order.
- Python `%timeit` and Java IJava/JShell cells run only inside their notebook
  kernels, not via plain Python or `javac`.
- After restructuring cells, the user re-runs the notebook to repopulate
  outputs; mention that rather than assuming outputs are current.

## Notes

When a problem surfaces something interesting (e.g. big-O vs real runtime),
write it up in `notes/` and link it from the `## LC <num>` heading. Example:
`notes/lc-242-big-o-vs-reality.md`.

## Environment

- This is a `uv` project, Python 3.12+. Run every Python, test, and notebook
  command through `uv run`. Use `uv sync` only to set up or refresh the
  environment. Python uses `ipykernel`; Java uses the project-local IJava
  kernelspec installed by `uv run python scripts/bootstrap_java_kernel.py`.
- Communication style: terse, short sentences, no preamble.

## Shared skills

- Canonical skills live in `.agents/skills/<name>/SKILL.md`.
- `.claude/skills` is a compatibility symlink to `../.agents/skills`; maintain
  one copy of each skill.
- In Codex, invoke with `$lc-new-problem`, `$lc-tests-timeits`, or
  `$lc-progress-sync`. In Claude Code, use the corresponding `/lc-...` command.
- If an agent cannot invoke another skill directly, read its `SKILL.md` and
  follow it within the requested task scope.
