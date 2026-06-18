# LC 242 — Valid Anagram: Big-O vs Reality in CPython

## The Problem

Given two strings `s` and `t`, return `True` if `t` is an anagram of `s`.

## Five Approaches Benchmarked

| Solution | Algorithm | Time Complexity | Space Complexity |
|----------|-----------|-----------------|------------------|
| **a** | `sorted(s) == sorted(t)` | O(n log n) | O(n) |
| **b_i** | `Counter(s) == Counter(t)` | O(n) | O(k) |
| **b_ii** | Manual dict, early exit on negative count | O(n) | O(k) |
| **b_iii** | Manual dict, single-pass increment/decrement | O(n) | O(k) |
| **c** | Fixed-size array `[0]*26` with `ord()` | O(n) | O(1) |

## Benchmark Results

### Short strings (7 chars): `"anagram"` vs `"nagaram"`

| Solution | Time |
|----------|------|
| **a (sorted)** | **613 ns** |
| b_ii (dict, early exit) | 1.04 us |
| b_iii (dict, single-pass) | 1.26 us |
| c (fixed array) | 2.01 us |
| b_i (Counter) | 3.27 us |

### Long strings (20k chars): `"a"*10000 + "b"*10000` shuffled

| Solution | Time |
|----------|------|
| **a (sorted)** | **369 us** |
| b_i (Counter) | 1.30 ms |
| b_iii (dict, single-pass) | 2.00 ms |
| c (fixed array) | 2.54 ms |
| b_ii (dict, early exit) | 2.58 ms |

## Key Observation

**The "worst" complexity solution (a) is the fastest at every scale tested.**

Theory says `c` is optimal — O(n) time, O(1) space. In practice it's among the slowest.

## Why Theory Inverts

1. **C vs interpreter**: `sorted()` runs Timsort in compiled C. Solutions b_ii, b_iii, and c loop character-by-character in Python bytecode. Interpreter overhead per character dominates.

2. **Counter overhead**: `Counter` (b_i) has object-creation cost that hurts on short strings. On long strings it's 2nd fastest because its internal `_count_elements` runs in C.

3. **Hidden constants in c**: `ord(ch) - ord('a')` is recomputed every iteration in pure Python. The O(1) space advantage is irrelevant — the constant factor from the interpreter loop kills it.

4. **Timsort is fast**: CPython's Timsort is highly optimized C code with excellent cache behavior. The O(n log n) factor is dwarfed by the lower constant.

## Takeaway

- **Big-O hides constants.** At practical sizes, whether code runs in C or in the Python interpreter matters more than the complexity class.
- **Interview answer**: present solution `c` (fixed array) as "optimal" — graders expect O(n)/O(1).
- **Production answer**: `sorted()` or `Counter` — both leverage C internals and are simpler to read.
- The crossover point where `c` beats `a` would require enormous `n` *and* a C implementation of the loop logic (e.g., via NumPy or a C extension).
