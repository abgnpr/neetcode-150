# Java Tests + Timeit

Use this reference only after Java has been selected. Java notebooks run on
IJava/JShell.

## Run config

Place this code cell after imports if it is missing:

```java
boolean RUN_TESTS = true;
boolean RUN_TIMEITS = true;
```

## Check the imports cell first

Before writing any harness, scan the solution cells and the Tests/Timeit code
you are about to add for types outside IJava's auto-imports. IJava 1.3.0 does
not use JShell's default imports — its `ijava-jshell-init.jshell` sets exactly:

```java
java.util.*  java.io.*  java.math.*  java.net.*
java.util.concurrent.*  java.util.prefs.*  java.util.regex.*
```

(plus implicit `java.lang.*`). Note what is **absent**: `java.util.stream` and
`java.util.function`, both of which plain `jshell` does import by default — so
a snippet that works in a terminal JShell can still fail in the notebook.

`java.util.stream` is the usual miss in this repo — `Collectors`, `IntStream`,
`Stream` — because `java.util.*` looks like it should cover them. Also common:
`java.util.function` (`Function`, `BiFunction`) and `java.time`.

Add any missing import to the existing imports cell rather than to the solution
or Tests cell, and note why:

```java
// IJava auto-imports java.lang/util/io/math/net — but NOT java.util.stream.
import java.util.stream.*;
```

This matters more than it looks. JShell rejects a whole class when any member
has an unresolved dependency, so one missing import makes *every* approach fail
at run time with `SPIResolutionException: resolution exception` and
`Unresolved dependencies` — including correct methods that never touched the
missing type. Catching it here costs one glance; missing it costs a full
notebook run and a confusing error. See `docs/java-notebooks.md`.

## Shape: registry + shared case table

Tests are built from two independent lists so approaches and cases grow
separately:

- `impls_<num>` — the registry. Adding an approach is **one line**.
- `tests_<num>` — the shared case table. Every implementation runs against
  every case, so cases stay identical across approaches.

Never write a harness that hardcodes a single method name, and never keep cases
in parallel arrays held in index lockstep — both force a rewrite when the user
adds an approach.

## Tests

Java method references need a functional interface matching the problem's
signature. Suffix the interface and records with the LC number so later problems
cannot invalidate earlier JShell declarations. Prefer a small problem-specific
interface over `java.util.function` types, which are not imported by
IJava 1.3.0.

```java
// Registry — add one line per implementation.
interface Fn_<num> {
    ResultType apply(InputType input);
}

record NamedFn_<num>(String name, Fn_<num> fn) {}
record TestCase_<num>(String label, InputType input, ResultType expected) {}

var impls_<num> = List.of(
    new NamedFn_<num>("lc_<num>a", <ref to a>),
    new NamedFn_<num>("lc_<num>b", <ref to b>)
);

// Shared cases — every implementation runs against all of these.
var tests_<num> = List.of(
    new TestCase_<num>("basic", inputValue, expectedValue)
);

if (!RUN_TESTS) {
    System.out.println("RUN_TESTS is off — skipping LC <num> tests");
} else {
    for (var impl : impls_<num>) {
        System.out.printf("%nTesting %s%n", impl.name());
        int passed = 0;
        int failed = 0;

        for (int i = 0; i < tests_<num>.size(); i++) {
            var test = tests_<num>.get(i);
            try {
                var result = impl.fn().apply(test.input());

                if (Objects.equals(result, test.expected())) {
                    passed++;
                    System.out.printf("  ✅ Test %d (%s): PASS%n", i + 1, test.label());
                } else {
                    failed++;
                    System.out.printf(
                        "  ❌ Test %d (%s): FAIL%n     Input:    %s%n     Expected: %s%n     Got:      %s%n",
                        i + 1, test.label(), test.input(), test.expected(), result
                    );
                }
            } catch (Exception error) {
                failed++;
                System.out.printf(
                    "  💥 Test %d (%s): ERROR%n     Input: %s%n     %s: %s%n",
                    i + 1, test.label(), test.input(),
                    error.getClass().getSimpleName(), error.getMessage()
                );
            }
        }

        System.out.printf("%nSummary: %d passed, %d failed%n", passed, failed);
    }
}
```

### Method references in the registry

Solutions are top-level JShell methods, one approach per code cell, so the
registry entry is `input -> lc_<num>a(input)`.

Do not wrap approaches in a `class LC_<num>` and do not restructure the user's
solution cell into one. A wrapper forces every approach into a single cell,
which means approaches can no longer be run or edited independently and each
one has to be labelled in a comment instead of by its own `###` markdown
heading. The only exception is a problem whose API genuinely requires a
stateful class (e.g. LC 271's codec pair, `LRUCache`); there, use
`LC_<num>::lc_<num>a`.

Register every implemented approach and variant, including one that is still
unfinished — a failing row is the signal the user wants. Never invent or
complete a method body to make a row pass.

### Adapting

- Define `Fn_<num>` with whatever `apply(...)` arity and primitive types the
  problem needs; a `boolean`/`int[]` signature needs its own interface because
  generics cannot hold primitives.
- Use `Arrays.equals`/`Arrays.deepEquals` for array results; `Objects.equals`
  does not compare array contents. Use `Arrays.toString` when printing arrays.
- `.clone()` array inputs (or copy mutable collections) at the call site so a
  mutating approach cannot corrupt later cases.
- Normalize unordered or multi-answer results before comparison.
- For codec problems, register named encoder/decoder pairs in `impls_<num>` and
  assert the round trip.

## Timeit

IJava 1.3.0 does not provide IPython's `%timeit`. Use a warm-up loop and
`System.nanoTime()` instead. Give helper names an LC suffix, and iterate the
same `impls_<num>` registry so benchmarks extend with no extra edit.

```java
Object[] benchmarkSink_<num> = new Object[1];

double benchmark_<num>(Runnable action, int warmups, int iterations) {
    for (int i = 0; i < warmups; i++) action.run();
    long started = System.nanoTime();
    for (int i = 0; i < iterations; i++) action.run();
    return (System.nanoTime() - started) / (double) iterations;
}

InputType shortInput_<num> = ...;

// Worst case: <why this is the worst case>.
InputType stressInput_<num> = ...;

if (!RUN_TIMEITS) {
    System.out.println("RUN_TIMEITS is off — skipping LC <num> timeits");
} else {
    for (var impl : impls_<num>) {
        double shortNs = benchmark_<num>(
            () -> benchmarkSink_<num>[0] = impl.fn().apply(shortInput_<num>),
            1_000,
            10_000
        );
        double stressNs = benchmark_<num>(
            () -> benchmarkSink_<num>[0] = impl.fn().apply(stressInput_<num>),
            20,
            100
        );
        System.out.printf(
            "%n--- %s ---%nshort:  %,.1f ns/op%nstress: %,.1f ns/op%n",
            impl.name(), shortNs, stressNs
        );
    }
}
```

Build the stress input so no approach can early-exit (e.g. for a
duplicate-detection problem, all-distinct values), and comment why. Adjust
warmups/iterations so the whole cell finishes promptly. If inputs are mutable,
create a fresh copy inside the timed action and accept that copying is part of
the measured operation. These numbers are lightweight comparisons, not
JMH-quality JVM microbenchmarks.
