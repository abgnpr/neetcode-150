---
name: lc-new-problem
description: Scaffold a new LeetCode problem into the right topic notebook in neetcode-150 — heading, approach cells, and (via lc-tests-timeits) Tests/Timeit. Use when adding/starting a new LC question, scaffolding a problem, or beginning a new topic notebook.
---

# LC New Problem Scaffold

Sets up a fresh LeetCode question in the correct topic notebook, matching the
fixed per-question layout, then hands off to `lc-tests-timeits` for the Tests and
Timeit cells. Front half of the per-problem workflow; that skill is the back half.

## Inputs to gather

- **LC number** and **title** (e.g. 238, "Product of Array Except Self").
- **Topic** — one of the NeetCode topics (see `PROGRESS.md` section headers).
- **Approaches** — at least one. Each needs a name + time/space complexity. If the
  user only gives one, scaffold that; leave room to add `b`, `c` later.

First check the problem isn't already scaffolded: grep `PROGRESS.md` and the
topic notebook for the LC number. If a row/cell already exists, stop and tell the
user rather than appending a duplicate.

If the user asks for "just headings and solution cells" (or otherwise skips
approach details), use **skeleton mode** — see below. Don't press for names or
complexities they didn't give.

## Topic → notebook file

One notebook per topic, at the repo root. Filename = topic in Title Case with
`&` and `/` replaced by `and`, `.ipynb` extension:

| Topic | File |
|-------|------|
| Arrays & Hashing | `Arrays and Hashing.ipynb` |
| Heap / Priority Queue | `Heap and Priority Queue.ipynb` |
| Two Pointers | `Two Pointers.ipynb` |
| 1-D DP | `1-D DP.ipynb` |

(Same rule for the rest.) If the file exists, append to it. If not, create it.

## Creating a new topic notebook

Three cells first:

1. markdown title: `# <Topic>`
2. code imports:
   ```python
   import heapq
   from collections import Counter, defaultdict
   ```
   Trim/extend imports to what the topic needs. Use built-in generic types
   (`list`, `dict`, `tuple`) and `collections.defaultdict`, not deprecated
   `typing` aliases.
3. code run-config (the toggles every Tests/Timeit cell checks):
   ```python
   # Run config — every Tests / Timeit cell below checks these toggles.
   # Flip to False to skip that category when you re-run the notebook.
   RUN_TESTS = True
   RUN_TIMEITS = True
   ```

## Per-problem block (append at end of notebook)

Follow the notebook editing branches in the repository's `AGENTS.md`:
**Claude Code** uses `NotebookEdit` when available (`edit_mode: insert`, after
the current last cell); **Codex and other agents** use Python with `nbformat`.
If Claude lacks `NotebookEdit`, use the same `nbformat` fallback. Preserve cell
IDs and metadata, validate the notebook, and never hand-edit the JSON.

Add cells in this order:

1. **Heading** (markdown) — divider + LC tag + title, optionally a notes link or
   variable definitions:
   ```markdown
   ---

   ## LC <num>

   <Title> — [optional Note](notes/lc-<num>-...md)
   ```
2. For each approach `<letter>` (a, b, c, ...):
   - one markdown cell:
     ```markdown
     ### <letter>. <Approach>
     - Time: $O(...)$
     - Space: $O(...)$
     ```
   - code: `def lc_<num><letter>_...(...):` — the solution.
   - Variants of one approach: separate code cells named `lc_<num><letter>_i`,
     `lc_<num><letter>_ii`, each under its own approach heading and complexity
     bullets when their complexity differs.
3. **Tests** and **Timeit** — follow **`lc-tests-timeits`**. Invoke it if supported;
   otherwise read `.agents/skills/lc-tests-timeits/SKILL.md` and follow its steps.

### Skeleton mode

When the user wants only headings + empty solution cells (no approach names or
complexities yet):

- Heading cell as above (divider + `## LC <num>` + title).
- One bare approach markdown per approach: `### a.` (no name, no complexity).
- One stub code cell each: `def lc_<num>a_<slug>(...): pass`. Pick a short slug
  from the title; leave the signature minimal.
- **Skip Tests/Timeit** — there's nothing to test yet. Don't chain
  `lc-tests-timeits`. Offer it for when the solutions are filled in.

The user fills in names, complexities, and bodies later; replace `### a.` with
an approach heading plus its complexity bullets:

```markdown
### a. <Approach>
- Time: $O(...)$
- Space: $O(...)$
```

Rules (from AGENTS.md):
- Each approach Markdown cell has a `###` heading followed by `- Time:` and
  `- Space:` bullets. `### Tests` and `### Timeit` are always `###`.
- Function names: `lc_<num><letter>` (+ `_i`, `_ii` for variants).
- No debug `print()` in solution cells.
- Solution cells must come before their Tests/Timeit cells.

## After scaffolding

1. Chain **`lc-tests-timeits`** for the Tests + Timeit cells.
2. Update `PROGRESS.md`: in the problem's topic table tick **P1** ✅, fill
   **Pattern** and confirm **Diff**, leave **Solo?** blank. Bump the P1 Summary
   count. Or just run **`lc-progress-sync`** to reconcile everything at once.
3. `%timeit` is a Jupyter magic — outputs only populate when the user re-runs the
   notebook. Tell them to re-run; don't claim outputs are current.
