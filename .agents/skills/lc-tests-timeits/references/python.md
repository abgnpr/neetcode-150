# Python Tests + Timeit

Use this reference only after Python has been selected.

## Run config

Place this code cell after imports if it is missing:

```python
# Run config — every Tests / Timeit cell below checks these toggles.
RUN_TESTS = True
RUN_TIMEITS = True
```

## Tests

Keep `fns_<num>` and `tests_<num>` outside the guard:

```python
fns_<num> = [lc_<num>a, lc_<num>b]

tests_<num> = [
    # (inputs..., expected)
    (..., expected),  # edge-case label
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

Adapt comparison for the output type. For round-trip codecs, store
`(encode, decode)` pairs and check `decode(encode(input)) == input`.

## Timeit

```python
<short input vars>
<large/stress input vars>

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

Only Python uses IPython `%timeit`. It runs inside the notebook, not plain
Python.
