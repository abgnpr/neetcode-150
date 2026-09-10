---
name: lc-tests-timeits
description: Add Tests and Timeit cells for a LeetCode solution in the neetcode-150 notebooks. Use whenever a new LC problem solution is added, or the user asks for tests/timeits/benchmarks for an LC question. Follows the established LC 242 / LC 1 pattern.
---

# LC Tests + Timeit Pattern

Standard structure for every LeetCode question in the neetcode-150 notebooks.
Match this layout exactly so all questions stay consistent and navigable.

## Notebook editing

Follow the notebook editing branches in the repository's `AGENTS.md`:
**Claude Code** uses `NotebookEdit` when available; **Codex and other agents**
use Python with `nbformat`. If Claude lacks `NotebookEdit`, use `nbformat` too.
Preserve cell IDs, metadata, and unrelated outputs; validate before saving.
Do not manually edit notebook JSON.

## Cell layout per question

```
## LC <num>          (markdown — title, optional link to a note)
### a. <Approach>                                  (markdown)
- Time: $O(...)$
- Space: $O(...)$
<code: lc_<num>a fn>
### b. <Approach>                                  (markdown)
- Time: $O(...)$
- Space: $O(...)$
<code: lc_<num>b fn(s)>   (variants b_i, b_ii, ... each its own cell)
### c. <Approach>                                  (markdown)
- Time: $O(...)$
- Space: $O(...)$
<code: lc_<num>c fn>
### Tests                                           (markdown)
<code: tests block>
### Timeit                                          (markdown)
<code: timeit block>
```

- Each approach uses one Markdown cell: a `###` heading followed by `- Time:`
  and `- Space:` complexity bullets. `### Tests` and `### Timeit` are also
  always `###`.
- Remove debug `print()` calls from solutions before adding tests.

## Run-config toggles (notebook-wide)

Every notebook has a config code cell right after the imports cell:

```python
# Run config — every Tests / Timeit cell below checks these toggles.
# Flip to False to skip that category when you re-run the notebook.
RUN_TESTS = True
RUN_TIMEITS = True
```

Tests cells gate on `RUN_TESTS`, Timeit cells on `RUN_TIMEITS`. If the cell is
missing (older notebook), add it. The two blocks below already obey the toggles.

## Tests block

**Report, don't assert.** Each test is caught and printed (✅ PASS / ❌ FAIL /
💥 ERROR); a failure or exception does not stop the run — every function gets
tested against every case and the cell ends with a per-function `Summary` line.
This way one buggy variant doesn't hide the results of the others.

```python
fns_<num> = [lc_<num>a, lc_<num>b, lc_<num>c]   # every variant

tests_<num> = [
    # (inputs..., expected)
    (..., expected),   # inline comment naming the edge case
]

if not RUN_TESTS:
    print("RUN_TESTS is off — skipping LC <num> tests")
else:
    for fn in fns_<num>:
        print(f"\nTesting {fn.__name__}")

        passed = 0
        failed = 0

        for i, (*inputs, expected) in enumerate(tests_<num>, start=1):
            try:
                result = fn(*inputs)

                if result == expected:
                    passed += 1
                    print(f"  ✅ Test {i}: PASS")
                else:
                    failed += 1
                    print(
                        f"  ❌ Test {i}: FAIL\n"
                        f"     Input:    {inputs!r}\n"
                        f"     Expected: {expected!r}\n"
                        f"     Got:      {result!r}"
                    )

            except Exception as e:  # noqa: BLE001
                failed += 1
                print(
                    f"  💥 Test {i}: ERROR\n"
                    f"     Input: {inputs!r}\n"
                    f"     {type(e).__name__}: {e}"
                )

        print(f"\nSummary: {passed} passed, {failed} failed")
```

- `fns_<num>` and `tests_<num>` are defined **outside** the `if` — the Timeit
  cell reuses `fns_<num>`, so it must exist even when `RUN_TESTS` is off.
- Only the report loop is gated.
- One `fns_<num>` list holding every approach/variant function object.
- One `tests_<num>` list of `(inputs..., expected)` tuples, each with a comment.
- Loop fns × tests; `try`/`except` each case; tally `passed`/`failed`; print a
  per-function `Summary`. **Never `assert`** — a wrong answer must be reported,
  not raised.
- Normalize **before comparing** when multiple answers are valid: compute
  `result` and a normalized `expected` (e.g. `tuple(sorted(...))` for index
  pairs, `sorted(...)` for unordered lists, a `normalize_groups` helper for
  group-anagram), then compare and print the normalized forms.
- For codec/round-trip problems (e.g. LC 271) the loop is over
  `(encode, decode)` pairs and the test is `decode(encode(strs)) == strs`; same
  ✅/❌/💥 + `Summary` shape.

### Edge cases to cover
basic case, empty input, single element, duplicates, negatives/zeros,
no-solution or unsatisfiable, mismatched lengths, all-same elements, max/min bounds.

## Timeit block

```python
<short input vars>
<long/stress input vars>

if not RUN_TIMEITS:
    print("RUN_TIMEITS is off — skipping LC <num> timeits")
else:
    for fn in fns_<num>:
        print(f"\n--- {fn.__name__} ---")
        print("short input:")
        %timeit fn(<short>)
        print("long input:")
        %timeit fn(<long>)
```

- Input vars stay outside the `if`; only the `%timeit` loop is gated.
- `%timeit` works inside the `else:` block — IPython transforms the magic
  wherever it appears.
- Always two regimes: a tiny input and a large/stress input. Constants vs big-O
  only show up when both are measured.
- Keep the large input sane so O(n^2) solutions don't hang. For quadratic
  brute force, cap n around 1000 and place the answer at the worst-case spot.
- `%timeit` is a Jupyter line magic — these cells only run inside the notebook.

## PROGRESS.md row

The problem already has a row in `PROGRESS.md` (it lists all 146 upfront, grouped
by topic). After adding Tests/Timeit, update that row in its topic table:

```markdown
| <LC#> | <Title> | ✅ | ⬜ | ⬜ | <Pattern> | <Diff> | | | <Note> |
```

- Columns: `LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note`.
- Tick the active pass column (**P1** for a first solve) `✅`; leave later passes `⬜`.
- **Pattern**: the algorithmic pattern (hashmap, two-pointer, sliding window, etc.)
- **Solo?**: leave blank — the user fills this in honestly.
- **Note**: link to a `notes/` write-up, or flag a `# generated: todo` variant.
- Bump the per-pass count in the **Summary** table.

Or just run **`lc-progress-sync`** to reconcile the whole tracker from the
notebooks at once.

## Notes
- Run order matters: solution cells must execute before Tests/Timeit cells.
- If results are interesting (theory vs reality), write a note in `notes/` and
  link it from the `## LC <num>` heading. See `notes/lc-242-big-o-vs-reality.md`.
