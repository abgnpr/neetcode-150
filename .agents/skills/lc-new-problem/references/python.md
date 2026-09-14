# Python scaffold

Use this reference only after Python has been selected.

## New topic notebook

Create these cells first:

1. Markdown: `# <Topic>`
2. Imports appropriate to the topic, for example:
   ```python
   import heapq
   from collections import Counter, defaultdict
   ```
   Use built-in generic types (`list`, `dict`, `tuple`), not deprecated
   `typing` aliases.
3. Run config:
   ```python
   # Run config — every Tests / Timeit cell below checks these toggles.
   RUN_TESTS = True
   RUN_TIMEITS = True
   ```

Set Python kernelspec/language metadata consistent with the existing topic
notebooks.

## Solution cells

Use top-level functions named `lc_<num><letter>`; descriptive suffixes already
used by the notebook may be retained. Variants are `lc_<num><letter>_i`,
`lc_<num><letter>_ii`, etc. Leave no debug `print()` calls.

Skeleton example:

```python
def lc_<num>a_<slug>(...):
    pass
```

## Tests cell

Scaffold the harness in the registry + shared-case-table shape so the user can
add approaches without rewriting it. Keep both collections outside the guard.

```python
# Registry — add one line per implementation.
fns_<num> = [lc_<num>a]

# Shared cases — every implementation runs against all of these.
tests_<num> = [
    # (inputs..., expected)
    (..., expected),  # <case label>
]

if not RUN_TESTS:
    print("RUN_TESTS is off — skipping LC <num> tests")
else:
    for fn in fns_<num>:
        print(f"\nTesting {fn.__name__}")
        passed = failed = 0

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

Label each case with a trailing comment. Copy mutable inputs at the call site
if a solution may mutate them, and adapt the comparison to the output type.

Because the stub raises, every case reports 💥 ERROR until the user writes a
real body. That is expected — do not soften the stub to make tests pass.
