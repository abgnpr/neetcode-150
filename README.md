# Neetcode 150

Worked solutions to the [NeetCode 150](https://neetcode.io/practice) problems,
organized as Jupyter notebooks grouped by topic. Each problem documents multiple
approaches with complexity analysis, correctness tests, and runtime benchmarks.

## Progress

See [PROGRESS.md](PROGRESS.md) for the per-problem tracking sheet and
weak-pattern index.

## Layout

```
.
├── notebooks/                 # one notebook per topic and language
│   ├── <Topic>.ipynb          # Python
│   └── <Topic>.java.ipynb     # Java
├── PROGRESS.md                # per-problem tracking & weak-pattern index
├── coach/                     # coaching prompt & per-problem session logs
│   ├── README.md              # coaching entry point
│   ├── socratic-algo-coach.md  # canonical coaching prompt
│   └── log/                   # LC-<num>.md session notes
├── docs/                      # study workflow & prep guidance
│   ├── workflow.md
│   ├── prep-protocol.md
│   ├── interview-coverage-boundary.md
│   └── java-notebooks.md
├── notes/                     # deep-dive write-ups, linked from the notebooks
│   └── lc-242-big-o-vs-reality.md
├── scripts/                   # uv-invoked setup and local-server helpers
│   ├── bootstrap_java_kernel.py
│   └── java_notebook_server.py
├── .agents/skills/            # shared repo skills (canonical)
├── .claude/skills             # symlink to ../.agents/skills for Claude Code
└── pyproject.toml             # uv project, Python 3.12+
```

## Coaching

Start with the [coaching guide](coach/README.md) and its
[Socratic Algorithm Coach prompt](coach/socratic-algo-coach.md). Session notes
live in `coach/log/`; standalone technical write-ups live in `notes/`.

## Per-question structure

Inside a notebook each problem follows a fixed layout:

- `## LC <num>` — title (optionally linking to a `notes/` write-up)
- `### a. / b. / c. ...` — one heading per approach, with time/space complexity,
  each followed by a single solution cell holding that one approach as a
  top-level function/method. Names are `lc_<num><letter>`. Keeping one approach
  per cell means each can be run and edited on its own, labelled by its heading
  rather than by an in-cell comment.
- `### Tests` — a registry of every approach (`fns_<num>` in Python,
  `impls_<num>` in Java) and a shared `tests_<num>` case table run against each
  one. The two lists are independent, so adding an approach is one line.
- `### Timeit` — short and large-input benchmarks for every approach (`%timeit`
  in Python; warmups plus `System.nanoTime()` in Java).

Tests and Timeit code cells are collapsed by default in compatible notebook
frontends; expand them when you want to inspect or edit the harness.

A run-config cell near the top of each notebook defines `RUN_TESTS` and
`RUN_TIMEITS` (both `True` by default). Every Tests cell obeys `RUN_TESTS` and
every Timeit cell obeys `RUN_TIMEITS` — flip a toggle and re-run to skip that
category notebook-wide (handy to re-run solutions without waiting on benchmarks).

The benchmarks exist to show where textbook big-O and real runtime diverge —
see [notes/lc-242-big-o-vs-reality.md](notes/lc-242-big-o-vs-reality.md) for a
worked Python example.

## Setup

### Python notebooks

```bash
uv sync
```

Then open any notebook and run cells top to bottom (solution cells must run
before their Tests/Timeit cells). `%timeit` is a Jupyter magic — these cells only
work inside the notebook.

### Java notebooks

Java notebooks use [IJava](https://github.com/SpencerPark/IJava), a Jupyter
kernel backed by JShell. The kernel is installed into this project's `.venv`, so
it is separate from global Jupyter configuration. You need a JDK (not merely a
JRE); Java 21 is the version used by this repository. See [Java notebook
notes](docs/java-notebooks.md) for JShell's default imports and imports you must
write explicitly.

Run the version-controlled bootstrap script from the repository root:

```bash
uv run python scripts/bootstrap_java_kernel.py
```

It checks for `jshell`, runs `uv sync`, downloads pinned IJava `1.3.0`, and
installs its `java` kernelspec into `.venv`. Re-run it whenever `.venv` is
deleted or recreated.

#### VS Code

For Python notebooks, select the `neetcode-150` Python environment from the
kernel picker.

For IJava, VS Code may not surface an environment-local non-Python kernelspec
in its normal picker. Use the lifecycle script to start the project-local
Jupyter server:

```bash
uv run python scripts/java_notebook_server.py start
```

It prints a unique localhost URL containing a short-lived token. In any
`<Topic>.java.ipynb` notebook, select **Kernel** → **Select Another
Kernel...** → **Existing Jupyter Server...**, then paste that URL and choose
**Java** from the server's kernel list.

Check the URL/status or stop the server when you are done:

```bash
uv run python scripts/java_notebook_server.py status
uv run python scripts/java_notebook_server.py stop
```

For an arrow-key terminal menu for the local Java Jupyter server on any
platform, run:

```bash
uv run python menu.py
```

It uses [`fzf`](https://github.com/junegunn/fzf) when available on `PATH`, with
the built-in arrow-key interface as a dependency-free fallback. Add `--no-fzf`
to force the fallback.

The server binds only to localhost. Its state, log, and token are stored in the
gitignored `.jupyter-java-server/` directory.

## Agent skills

Three repo-specific skills automate the per-problem loop (full guide:
[docs/workflow.md](docs/workflow.md)). Skills live in `.agents/skills/`, with a
compatibility symlink at `.claude/skills`. Codex uses `$lc-new-problem`,
`$lc-tests-timeits`, and `$lc-progress-sync`; Claude Code uses the slash commands
below. Other agents can read the corresponding `SKILL.md` and follow its steps.

| Command | Does | When |
|---------|------|------|
| `/lc-new-problem` | From a copied prompt, add approach/complexity placeholders, two TODO stubs (`a` and `b`) in their own cells, and collapsed Tests; never add a solution, Timeit, or progress tick | starting an unsolved LC question |
| `/lc-tests-timeits` | Finalize the existing Tests cell and add a collapsed, language-appropriate Timeit cell without duplicating either | after replacing the TODO stubs with solutions |
| `/lc-progress-sync` | Reconcile [PROGRESS.md](PROGRESS.md) against completed notebook solutions | after tests and benchmarks are ready, or to check for drift |

Typical usage:

1. Paste the full problem and invoke `$lc-new-problem` in Codex or
   `/lc-new-problem` in Claude Code. Specify Python or Java.
2. Fill in the approach names, time/space complexity, and TODO stubs yourself.
   Add a `### c.` heading plus one more cell for any further approach.
3. Invoke `$lc-tests-timeits` or `/lc-tests-timeits` to finalize tests and add
   benchmarks.
4. Run the notebook, then invoke `$lc-progress-sync` or `/lc-progress-sync` to
   update the shared tracker.

### Claude Code model guidance

Set it with `/model` before invoking. Cheap tier to *track*, top tier to
*write* — pick whichever current model sits in each tier:

| Task | Tier |
|------|------|
| `/lc-progress-sync` (mechanical reconcile) | fastest/cheapest — or mid-tier for extra care |
| `/lc-new-problem` scaffolding | mid-tier |
| Writing solutions + tests/timeits | most capable — the intelligence-sensitive part |
| Hard problems (Hard DP, Advanced Graphs, Median of Two Sorted Arrays) | most capable, with extended thinking |

## Conventions for contributors

New problems follow the structure above. The end-to-end study loop and the skills
that automate it are documented in [docs/workflow.md](docs/workflow.md). Agents
working in this repo should read [AGENTS.md](AGENTS.md); the per-problem skills
(`lc-new-problem`, `lc-tests-timeits`, `lc-progress-sync`) live under
`.agents/skills/`.
