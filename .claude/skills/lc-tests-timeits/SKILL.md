---
name: lc-tests-timeits
description: Add Tests and Timeit cells for a LeetCode solution in the neetcode-150 notebooks. Use whenever a new LC problem solution is added, or the user asks for tests/timeits/benchmarks for an LC question. Follows the established LC 242 / LC 1 pattern.
---

# LC Tests + Timeit Pattern

Standard structure for every LeetCode question in the neetcode-150 notebooks.
Match this layout exactly so all questions stay consistent and navigable.

## Cell layout per question

```
## LC <num>          (markdown — title, optional link to a note)
### a. <Approach>: time $O(...)$; space $O(...)$   (markdown)
<code: lc_<num>a fn>
### b. <Approach>: ...                              (markdown)
<code: lc_<num>b fn(s)>   (variants b_i, b_ii, ... each its own cell)
### c. <Approach>: ...                              (markdown)
<code: lc_<num>c fn>
### Tests                                           (markdown)
<code: tests block>
### Timeit                                          (markdown)
<code: timeit block>
```

- Approach headings are always `###`. So are `### Tests` and `### Timeit`.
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
        for *inputs, expected in tests_<num>:
            result = fn(*inputs)
            assert result == expected, f"{fn.__name__}({inputs}) = {result}, expected {expected}"
        print(f"{fn.__name__}: all tests passed")
```

- `fns_<num>` and `tests_<num>` are defined **outside** the `if` — the Timeit
  cell reuses `fns_<num>`, so it must exist even when `RUN_TESTS` is off.
- Only the assert loop is gated.
- One `fns_<num>` list holding every approach/variant function object.
- One `tests_<num>` list of `(inputs..., expected)` tuples, each with a comment.
- Loop fns × tests, assert, print a per-function pass line.
- Normalize output when multiple answers are valid (e.g. `tuple(sorted(fn(...)))`
  for index pairs, `sorted` for unordered lists, sort groups for group-anagram).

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
