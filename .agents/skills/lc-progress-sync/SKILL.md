---
name: lc-progress-sync
description: Reconcile PROGRESS.md against the actual notebook contents in neetcode-150 — tick pass columns where solutions exist, flag todo stubs, recompute Summary counts. Use when asked to sync/update progress, after adding problems, or to check the tracker isn't drifting.
---

# LC Progress Sync

Keeps `PROGRESS.md` in step with what's actually solved in the topic notebooks.
The tracker is hand-edited during study, so it drifts — this is the objective
reconciliation pass.

## What counts as "done"

A problem is done for a pass when a Python or Java topic notebook contains a
worked solution: a `## LC <num>` heading with at least one real
`lc_<num><letter>` Python function or Java JShell method (not a stub) **and** a
Tests cell. Python `pass`/`...`, Java `UnsupportedOperationException("TODO")`,
and `generated: todo` markers are not done — flag them instead.

## Steps

1. **Read every topic notebook** under `notebooks/` (`notebooks/*.ipynb`). Both
   `<Topic>.ipynb` (Python) and `<Topic>.java.ipynb` (Java) count. Parse problems
   by their `## LC <num>` headings. Cheap way to enumerate per notebook:
   ```python
   import json
   nb = json.load(open('notebooks/Arrays and Hashing.ipynb'))
   for c in nb['cells']:
       src = ''.join(c['source'])
       print(c['cell_type'], src.splitlines()[0] if src.strip() else '(empty)')
   ```
   Note each LC number present, its language, whether it has a real solution and
   Tests cell, and any TODO/empty-body variants.

2. **Read `PROGRESS.md`.** Merge Python and Java evidence by LC number; two
   language implementations still represent one pass. For every solved LC
   number, in its topic table:
   - Tick the relevant pass column (**P1** for a first solve) `✅`. Don't downgrade
     a pass the user already ticked; only fill `⬜ → ✅`.
   - If a variant is a `todo`/stub, append a short note in the **Note** column
     (e.g. "heap variant (b) still todo") rather than marking it undone.
   - Leave **Solo?** exactly as the user set it — never fabricate it.
   - Fill **Pattern**/**Diff** only if obvious and currently blank.

3. **Recompute the Summary** table — count `✅` per pass column across all tables
   and write `P1 <n> / 146`, `P2 ...`, `P3 ...`. Update the "Started:" topic line
   to list topics that have any solved problem.

4. **Report a diff**: which rows changed, which `todo` stubs remain, and any LC
   number in a notebook that's missing from `PROGRESS.md` (or vice-versa).

## Guardrails

- Objective only: a row changes because the notebook proves it, not by guess.
- Never overwrite the user's **Solo?** or a higher pass they've already ticked.
- The tracker has 146 rows (echobash list). If a notebook has an LC not in the
  table, surface it — don't silently add unless asked.
