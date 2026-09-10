---
name: lc-new-problem
description: Scaffold a new Python or Java LeetCode problem into the correct topic notebook in neetcode-150, then add language-appropriate Tests and Timeit cells. Use when adding, starting, or scaffolding an LC question or topic notebook.
---

# LC New Problem Scaffold

Create a fresh LeetCode question in the correct language-specific topic
notebook, matching the repository layout, then hand off to `lc-tests-timeits`.

## Establish the language first

Language is a required input. If the current request does not explicitly choose
**Java** or **Python**, ask the user which one to use and wait for the answer
before editing. Do not infer it from the active notebook, existing solutions, or
the language used for the previous problem. Do not ask again when the user
already chose a language in the current request.

After the language is established, read exactly one scaffold reference:

- Python: [references/python.md](references/python.md)
- Java: [references/java.md](references/java.md)

## Other inputs

- **LC number** and **title**.
- **Topic** — use the matching `PROGRESS.md` section.
- **Approaches** — at least one name with time/space complexity unless the user
  requests skeleton mode.

Check `PROGRESS.md` and the target-language notebook before editing. An LC
problem already present in the target-language notebook is a duplicate: stop
and report it. The same problem in the other language is allowed.

## Topic notebook names

All topic notebooks live in `notebooks/`. Convert the topic to Title Case and
replace `&` and `/` with `and`:

| Topic | Python | Java |
|---|---|---|
| Arrays & Hashing | `notebooks/Arrays and Hashing.ipynb` | `notebooks/Arrays and Hashing.java.ipynb` |
| Heap / Priority Queue | `notebooks/Heap and Priority Queue.ipynb` | `notebooks/Heap and Priority Queue.java.ipynb` |
| Two Pointers | `notebooks/Two Pointers.ipynb` | `notebooks/Two Pointers.java.ipynb` |
| 1-D DP | `notebooks/1-D DP.ipynb` | `notebooks/1-D DP.java.ipynb` |

Use the same rule for other topics. Append when the target notebook exists;
otherwise create it using the selected language reference.

## Shared per-problem layout

Append cells in this order:

1. Markdown heading:
   ```markdown
   ---

   ## LC <num>

   <Title> — [optional Note](../notes/lc-<num>-...md)
   ```
2. For each approach, one Markdown cell:
   ```markdown
   ### <letter>. <Approach>
   - Time: $O(...)$
   - Space: $O(...)$
   ```
   followed by its solution code cell. Use `_i`, `_ii`, etc. for variants.
3. `### Tests`, a language-appropriate test cell, `### Timeit`, and a
   language-appropriate benchmark cell by following `lc-tests-timeits`.

Use notebook-relative `../notes/...` links because notebooks are under
`notebooks/`.

## Skeleton mode

When the user asks only for headings and empty solution cells:

- Add the problem heading.
- Add `### a.` (and further requested bare approach headings).
- Add language-appropriate TODO stubs from the selected reference.
- Skip Tests/Timeit and offer `lc-tests-timeits` after implementations exist.

## Notebook editing

Follow `AGENTS.md`. Codex and other agents use Python `nbformat` through
`uv run`; preserve cell IDs, metadata, ordering, unrelated outputs, and validate
before writing. Clear outputs/execution counts only for changed code cells.

## After scaffolding

1. Apply `lc-tests-timeits` using the already-selected language; do not ask the
   language a second time within this chained workflow.
2. Update the problem's `PROGRESS.md` row. A solution in either language counts
   for the same pass; never double-count a Python and Java implementation.
3. Tell the user to re-run the notebook to populate outputs.
