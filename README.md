# neetcode-150

Worked solutions to the [NeetCode 150](https://neetcode.io/practice) problems,
organized as Jupyter notebooks grouped by topic. Each problem documents multiple
approaches with complexity analysis, correctness tests, and runtime benchmarks.

## Progress

See [PROGRESS.md](PROGRESS.md) for the per-problem tracking sheet and
weak-pattern index.

## Layout

```
.
├── Arrays and Hashing.ipynb   # one notebook per NeetCode topic
├── PROGRESS.md                # per-problem tracking & weak-pattern index
├── notes/                     # deep-dive write-ups, linked from the notebooks
│   └── lc-242-big-o-vs-reality.md
├── .claude/skills/            # repo-specific Claude Code skills
└── pyproject.toml             # uv project, Python 3.12+
```

## Per-question structure

Inside a notebook each problem follows a fixed layout:

- `## LC <num>` — title (optionally linking to a `notes/` write-up)
- `### a. / b. / c. ...` — one heading per approach, with time/space complexity,
  followed by the solution cell(s). Function names are `lc_<num><letter>`.
- `### Tests` — a `fns_<num>` list of every approach and a `tests_<num>` list of
  `(inputs..., expected)` cases asserted against each function.
- `### Timeit` — `%timeit` benchmarks over a short and a large input for every
  approach.

The benchmarks exist to show where textbook big-O and real CPython runtime
diverge — see [notes/lc-242-big-o-vs-reality.md](notes/lc-242-big-o-vs-reality.md)
for a worked example.

## Setup

```bash
uv sync
```

Then open any notebook and run cells top to bottom (solution cells must run
before their Tests/Timeit cells). `%timeit` is a Jupyter magic — these cells only
work inside the notebook.

## Conventions for contributors

New problems follow the structure above. Agents working in this repo should read
[AGENTS.md](AGENTS.md); the Tests/Timeit pattern is automated by the
`lc-tests-timeits` skill under `.claude/skills/`.
