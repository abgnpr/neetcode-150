# Java Tests + Timeit

Use this reference only after Java has been selected. Java notebooks run on
IJava/JShell and use top-level methods.

## Run config

Place this code cell after imports if it is missing:

```java
boolean RUN_TESTS = true;
boolean RUN_TIMEITS = true;
```

## Tests

Java method references need a functional interface matching the problem's
signature. Use records/interfaces suffixed with the LC number so later problems
cannot invalidate earlier JShell declarations. Prefer a small problem-specific
interface over `java.util.function` types, which are not imported by IJava 1.3.0.

One-argument example:

```java
interface Fn_<num><T, R> {
    R apply(T input);
}

record NamedFn_<num><T, R>(String name, Fn_<num><T, R> fn) {}
record TestCase_<num><T, R>(String label, T input, R expected) {}

var fns_<num> = List.of(
    new NamedFn_<num><InputType, ResultType>("lc_<num>a", input -> lc_<num>a(input)),
    new NamedFn_<num><InputType, ResultType>("lc_<num>b", input -> lc_<num>b(input))
);

var tests_<num> = List.of(
    new TestCase_<num><InputType, ResultType>("basic", inputValue, expectedValue)
);

if (!RUN_TESTS) {
    System.out.println("RUN_TESTS is off — skipping LC <num> tests");
} else {
    for (var namedFn : fns_<num>) {
        System.out.println("\nTesting " + namedFn.name());
        int passed = 0;
        int failed = 0;

        for (int i = 0; i < tests_<num>.size(); i++) {
            var test = tests_<num>.get(i);
            try {
                var result = namedFn.fn().apply(test.input());
                if (Objects.equals(result, test.expected())) {
                    passed++;
                    System.out.printf("  ✅ Test %d (%s): PASS%n", i + 1, test.label());
                } else {
                    failed++;
                    System.out.printf(
                        "  ❌ Test %d (%s): FAIL%n     Expected: %s%n     Got:      %s%n",
                        i + 1, test.label(), test.expected(), result
                    );
                }
            } catch (Exception error) {
                failed++;
                System.out.printf(
                    "  💥 Test %d (%s): ERROR%n     %s: %s%n",
                    i + 1, test.label(), error.getClass().getSimpleName(), error.getMessage()
                );
            }
        }

        System.out.printf("%nSummary: %d passed, %d failed%n", passed, failed);
    }
}
```

Adapt the interface to the problem:

- Define `Fn_<num>` with an `apply(...)` method for multiple arguments or
  primitive-specialized signatures.
- Use `Arrays.equals`/`Arrays.deepEquals` for array results; `Objects.equals`
  does not compare array contents.
- Clone arrays or copy mutable collections before each call if a solution may
  mutate its input.
- Normalize unordered or multi-answer results before comparison.
- For codec problems, store named encoder/decoder objects and test the round
  trip.

## Timeit

IJava 1.3.0 does not provide IPython's `%timeit`. Use a warm-up loop and
`System.nanoTime()` instead. Give helper names an LC suffix.

```java
Object[] benchmarkSink_<num> = new Object[1];

double benchmark_<num>(Runnable action, int warmups, int iterations) {
    for (int i = 0; i < warmups; i++) action.run();
    long started = System.nanoTime();
    for (int i = 0; i < iterations; i++) action.run();
    return (System.nanoTime() - started) / (double) iterations;
}

InputType shortInput_<num> = ...;
InputType stressInput_<num> = ...;

if (!RUN_TIMEITS) {
    System.out.println("RUN_TIMEITS is off — skipping LC <num> timeits");
} else {
    for (var namedFn : fns_<num>) {
        double shortNs = benchmark_<num>(
            () -> benchmarkSink_<num>[0] = namedFn.fn().apply(shortInput_<num>),
            1_000,
            10_000
        );
        double stressNs = benchmark_<num>(
            () -> benchmarkSink_<num>[0] = namedFn.fn().apply(stressInput_<num>),
            20,
            100
        );
        System.out.printf(
            "%n--- %s ---%nshort: %,.1f ns/op%nstress: %,.1f ns/op%n",
            namedFn.name(), shortNs, stressNs
        );
    }
}
```

Adjust warmups/iterations so the whole cell finishes promptly. If inputs are
mutable, create a fresh copy inside the timed action and accept that copying is
part of the measured operation, or document and measure setup separately. These
numbers are lightweight comparisons, not JMH-quality JVM microbenchmarks.
