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
