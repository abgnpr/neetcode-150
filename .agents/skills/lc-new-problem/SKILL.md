---
name: lc-new-problem
description: Scaffold an unsolved Python or Java LeetCode problem from a copied prompt, adding only TODO solution skeletons and test cases. Use when starting a new practice problem; do not use to implement a solution.
---

# LC New Problem Scaffold

Create a language-specific practice scaffold. The user owns the solution: never
provide an algorithm, approach name, complexity analysis, or working method
body.

## Required inputs

- A copied LeetCode prompt, including its LC number, title, examples, and
  constraints when available.
- Language: Java or Python. Ask when it is not explicit.

Use the matching `PROGRESS.md` topic. Check the target-language notebook for an
existing `## LC <num>` heading and stop rather than duplicate it. An
implementation in the other language is allowed.

After selecting the language, read exactly one reference:

- Python: [references/python.md](references/python.md)
- Java: [references/java.md](references/java.md)

## Notebook location

All topic notebooks live under `notebooks/`. Convert the topic to Title Case
and replace `&` and `/` with `and`. For example, Arrays & Hashing uses
`notebooks/Arrays and Hashing.ipynb` for Python and
`notebooks/Arrays and Hashing.java.ipynb` for Java. Create the target notebook
when it does not exist; otherwise append the new problem.

## What to add

1. A divider, `## LC <num>` heading, and title. Include the LeetCode link when
   it was supplied in the copied prompt.
2. **Two** approach placeholders by default — `a` and `b` — each a Markdown
   cell with exactly this shape:
   ```markdown
   ### a. _(name your approach)_
   - Time: $O(?)$
   - Space: $O(?)$
   ```
   ```markdown
   ### b. _(name your approach)_
   - Time: $O(?)$
   - Space: $O(?)$
   ```
   These are placeholders for the user, not inferred hints. Most problems here
   are studied through more than one approach, and scaffolding two establishes
   the layout so adding `c` is an obvious copy. Scaffold more than two only if
   the user asks.
3. One language-appropriate TODO stub per placeholder — `lc_<num>a` and
   `lc_<num>b` — each a top-level function/method in **its own code cell**,
   directly after its own placeholder Markdown cell. Infer the signature from
   the prompt; both stubs share it. Each body must be visibly unfinished (`raise
   NotImplementedError("TODO")` in Python or `UnsupportedOperationException("TODO")`
   in Java).

   One approach per code cell is the repo's canonical layout, so the cells run
   `### a.` → stub `a` → `### b.` → stub `b`. Approaches stay independently
   runnable and are labelled by heading rather than by an in-cell comment. When
   the user later adds `c`, it is one more heading plus one more cell. In Java
   that means top-level JShell methods, never a `class LC_<num>` wrapper.
4. `### Tests` and a guarded, reporting test cell, built from two independent
   collections so the user can extend it without a rewrite:
   - a **registry** of named implementations (Python `fns_<num>`, Java
     `impls_<num>`) holding both stubs — adding a further approach is
     **one line**;
   - a **shared case table** (`tests_<num>`) of named cases that every
     registered implementation runs against.

   Loop registry × cases and report pass, fail, and exception outcomes per
   case, ending with `Summary: N passed, M failed`. Never hardcode a stub name
   in the harness body, and never hold cases in parallel arrays kept in
   index lockstep. Derive cases from the examples and relevant constraint
   boundaries, and name each one. The harness calls the TODO stubs, so it is
   expected to report errors for both until the user replaces them.

   This is the same shape `lc-tests-timeits` finalizes later, so a solved
   scaffold needs new cases and a Timeit cell — not a restructured harness.

Set the Tests code cell metadata to `collapsed: true` and
`jupyter.source_hidden: true` so it opens collapsed in compatible notebook
frontends.

Do not add `### Timeit`, a timing cell, approaches beyond the two placeholders,
or a solution.
Do not invoke `lc-tests-timeits` for a scaffold: after a real solution is added,
that skill finalizes the existing tests and adds benchmarks.

## Progress and editing

Do not alter `PROGRESS.md`; TODO stubs and tests are not a completed pass.
After the user implements a solution, use `lc-tests-timeits` to add benchmarks
and `lc-progress-sync` to reconcile the tracker.

Follow `AGENTS.md` for notebook edits: use `nbformat` through `uv run`, retain
unrelated cells and metadata, clear changed code-cell outputs, and validate the
notebook before writing. Tell the user to run the notebook after they replace
the TODO stubs.
