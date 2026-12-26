---
name: leetcode-java-harness
description: Generate a verified Java IJava/JShell Jupyter notebook test and benchmark harness JSON file for any LeetCode problem, ready for Antigravity (agy CLI) to splice into a .ipynb notebook. Use whenever the user pastes a LeetCode problem number and prompt, asks for a Java LC starter stub with tests and timeit cells, or wants a harness JSON file to append to their LeetCode notebook.
---
# LeetCode Java Harness

Generate a verified, 6-cell nbformat 4.5 JSON harness (starter stub, hidden Tests cell, and hidden Timeit benchmark cell) for Java IJava/JShell LeetCode notebooks, structured for Antigravity (`agy` CLI) to splice into a `.ipynb` file.

## When to Use

- The user pastes a LeetCode problem number and question prompt to get a Java notebook harness.
- The user asks to generate starter stub, `RUN_TESTS` test suite, and `RUN_TIMEITS` `System.nanoTime()` benchmark cells for one or more LeetCode problems.
- The user wants a JSON file formatted for `agy` CLI to append or insert cells into their Java `.ipynb` notebook.

## Steps

1. **Parse the problem and select the harness pattern**

   Extract the problem number `N`, title, difficulty, Java method or class signature, examples, constraints, and primary algorithmic topic (for `target_section`). Choose the pattern that matches the problem API:

   - **Standard function (default):** Stub a top-level method `lc_<N>(...)` (no `class Solution` wrapper, because IJava/JShell evaluates top-level declarations directly). Define `interface Fn_<N>`, `record NamedFn_<N>(String name, Fn_<N> fn) {}`, `record TestCase_<N>(...) {}`, `impls_<N>`, and `tests_<N>` so the user can benchmark multiple implementations side by side by adding one line to `impls_<N>`.
   - **Multiple valid answers:** Omit `expected` from `TestCase_<N>` and validate outputs with a predicate helper `isValid_<N>(...)` that checks the problem's invariant directly.
   - **Stateful design class (e.g., caches, key-value stores):** Stub the required class directly. Model test cases using `record Op_<N>(...) {}` and `record TestCase_<N>(String label, List<Op_<N>> ops) {}`, instantiating a fresh object per test case.
   - **Interactive or API-wrapper problem:** Define the problem's interface in the stub cell and add a counting wrapper class in the Tests cell to enforce call-count limits.

2. **Design thorough tests and a worst-case stress benchmark**

   - Create 10 to 14 test cases covering every prompt example, minimal sizes (0, 1, 2 elements), constraint boundaries, duplicates, ordering traps, and integer-bound edge cases.
   - Always pass defensive copies of mutable inputs (such as `test.nums().clone()` or deep-copied 2D arrays/lists) into `impl.fn().apply(...)` so an in-place implementation cannot corrupt data for other implementations.
   - Build two benchmark inputs in the Timeit cell: a `short` input (typically Example 1) and a `stress` input at or near maximum constraints engineered to avoid trivial early exits and force the worst-case time complexity.
   - Scale warmup and iteration counts to the problem's complexity so benchmarks finish in under a couple of seconds:
     - `O(1)` or `O(log n)` stress: `1_000` warmups, `100_000` iterations.
     - `O(n)` or `O(n log n)` at `n = 100_000`: `500` warmups, `5_000` iterations (reduce further for quadratic or allocation-heavy stress inputs).

3. **Verify every test case and stress input in Python**

   Before writing the output file, run a Python script in the Python interpreter with a reference implementation (brute-force or verified optimal) to assert every test case's expected output and confirm that all test and stress inputs obey every constraint from the prompt. Never write unverified expected answers by hand.

4. **Generate the 6-cell nbformat 4.5 JSON file**

   Build 6 cells with fresh 8-character hex IDs (`uuid.uuid4().hex[:8]`), `execution_count: null`, `outputs: []`, and line-array `source` strings (every line except the last ending with `\n`):

   1. **Markdown header:** `---\n\n## LC <N> - <Title> (<Difficulty>)`
   2. **Code stub:** `// LC <N> - TODO` followed by a minimal compiling stub returning a trivial default value so tests compile and fail cleanly until solved.
   3. **Markdown subheader:** `### Tests`
   4. **Code tests cell:** Set `"metadata": {"jupyter": {"source_hidden": true}}`. Gate execution with `if (!RUN_TESTS)`. Print per-test `✅` PASS, `❌` FAIL (showing Input, Expected, Got), or `💥` ERROR (showing exception type and message), plus `Summary: X passed, Y failed` per implementation.
   5. **Markdown subheader:** `### Timeit`
   6. **Code timeit cell:** Set `"metadata": {"jupyter": {"source_hidden": true}}`. Gate execution with `if (!RUN_TIMEITS)`. Store results in a 1-element `benchmarkSink_<N>` array to prevent JVM dead-code elimination, time with `benchmark_<N>(Runnable action, int warmups, int iterations)` using `System.nanoTime()`, and print `short` and `stress` `ns/op` for each registered implementation.

   Wrap the cells in a JSON object saved to `./lc_<N>_harness.json` (or `./lc_batch_harness.json` if the user submits multiple problems at once):

   ```json
   {
     "target_section": "# <Primary Topic>",
     "insertion_instructions": {
       "placement": "Append cells under target_section (create the section header if missing).",
       "setup_cells_note": "Ensure global imports and RUN_TESTS / RUN_TIMEITS boolean flags are defined above target_section.",
       "preservation_note": "Preserve each cell's exact id, metadata (including jupyter.source_hidden: true on Tests and Timeit cells), and source lines without reformatting other cells."
     },
     "cells": []
   }
   ```

   If the user also attached their `.ipynb` notebook in the current conversation, inspect its existing cells and populate exact cell IDs (`insert_after_cell_id`, `replace_empty_cell_id` if applicable, `insert_before_cell_id`) plus specific hoisting notes if setup cells sit below the target section.

5. **Deliver the file and `agy` command**

   Export the generated JSON file with its file tag, summarize the test count, stress input, and target section in a few concise bullets, and provide a ready-to-run `agy` CLI command to apply the JSON file to the notebook.

## Gotchas

- **Avoid JShell name collisions:** Suffix every top-level interface, record, list, input variable, sink, and benchmark helper with `_<N>` (such as `Fn_<N>`, `tests_<N>`, `benchmark_<N>`, `benchmarkSink_<N>`) because all cells share one JShell namespace.
- **Guard against Java integer overflow:** When generating large stress arrays in Java loops (such as `i * factor / n`), check whether intermediate products exceed `Integer.MAX_VALUE` and cast to `long` where needed.
- **Do not leak the solution:** Keep the starter stub empty with a default return unless the user explicitly asks for the solution.
- **Preserve collapsed cell state:** Always include `"jupyter": {"source_hidden": true}` on both the Tests and Timeit code cells so verbose harness code stays collapsed in VS Code and Jupyter.
