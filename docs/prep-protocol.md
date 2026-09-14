# Prep Protocol

Keep alongside `PROGRESS.md`. Read before every session.

---

## The 40-minute protocol (per problem, Pass 1)

### 1 — Constraints · max 3 min
- Read inputs, outputs, constraints.
- **State target time + space complexity out loud before writing code.**
- Use the table below to narrow the pattern space immediately.

### 2 — Invariant hunt · max 15 min (to ~18 min)
- Find the bottleneck.
- Name the structural invariant in one sentence.
- Attempt state compression — track *demand* (`need`), not *objects*.

### 3 — Guided eject · at the 20-min mark, only if fully stuck
- **Do NOT read the full editorial code.**
- Look up exactly two things: (1) the pattern name, (2) the core data structures for the state.
- Close the editorial. Derive the transitions yourself.

### 4 — Implement + stress test · max 20 min
- Write the code.
- **Run one adversarial input before calling it done.**
- Log honestly: ✅ solo · ⚠️ used the eject · ❌ needed full lookup.

---

## Non-negotiables (every single problem)

- Complexity stated *before* coding.
- One adversarial test *before* "done."
- Invariant named in one line.
- Result logged in the tracker, honestly.

---

## Pass strategy

- **Breadth before depth.** Finish Pass 1 across the whole set before starting Pass 2.
- Never attempt the same problem three times in one week.
- Stay in topic order — patterns compound.
- When a problem earns ⚠️/❌: add its pattern to **Weak Patterns**, drill a *sibling* before moving on.

---

## Two gears (assign by section, not per problem)

The 40-min protocol above is the **default**. But your real habit (see the
Arrays & Hashing notebook) is to do *studies*, not reps — 4–8 implemented
variants per problem, hand-derived complexity, full Tests + Timeit, and a
multi-hour Socratic session on top. That's ~4–8× a normal rep. At that rate
Pass 1 is 6–9 months and slows further on Trees / Graphs / DP. Fix: run two
gears and decide *which* by section, not by re-deciding every problem.

### Deep gear — the full ritual
Multiple distinct approaches · complexity derived · Socratic eject · 🧠 tag ·
cold re-derive scheduled. **Reserve for the first 1–2 problems of each new
pattern**, plus anything that genuinely fights you. ~30–40 problems total across
the whole set. This is where the transferable idea lives.

### Drill gear — reinforcement, 20–40 min
One clean solution · one adversarial test · one-line pattern note · move on.
The other ~100 problems. These cement a pattern you already cracked in deep gear;
they are not discovery.

**Rules that keep the gears honest:**
- Cap variants at **2** by default. Add a third only if it's a *different idea*,
  not different syntax. (Four variants of Two Sum taught little the second didn't.)
- A second approach is worth it only when it's a new *concept* (bucket-sort vs
  heap in 347 = yes; dict-get vs Counter = no).
- Budget **more** deep gear on Trees/Graphs/DP, **less** on
  Arrays/Two-Pointers/Stack where patterns are shallow. Let pace slow on the hard
  sections and don't fight it.

---

## The real metric: cold re-derive, not checkmarks

A problem is **not** done when P1 is ticked. A deep-gear (🧠) problem is done when
you've rebuilt it **cold, from a blank editor, days later** — logged in the
[Cold re-derive log](../PROGRESS.md#cold-re-derive-log).

- Twenty 🧠 problems that survive a week-later blank-editor test beat eighty
  ticked-and-forgotten.
- The log is also your **anti-drift mechanism**: something being *due* gives you a
  reason to come back. Missed weeks — not hard problems — are what break timelines.
- ❌ on a re-derive = re-study and push the Due date out. That's the loop working,
  not failing.

---

## Constraint → complexity → likely pattern

| Constraint | Budget | Look toward |
|------------|--------|-------------|
| n ≤ 10–12 | O(n!) / O(2ⁿ) | Backtracking, permutations |
| n ≤ 20–25 | O(2ⁿ) | Bitmask DP, subsets |
| n ≤ 100–500 | O(n³) | 2-D / interval DP |
| n ≤ 10³–10⁴ | O(n²) | DP, two nested loops |
| n ≤ 10⁵–10⁶ | O(n log n) | Sort, heap, binary search |
| n ≤ 10⁷+ | O(n) / O(log n) | Greedy + hashmap, two pointers, math |

---

## Why this loop (don't let it decay into rote)

- You're a **model-builder**. That's your edge under a top-tier interviewer who changes a constraint. Protect it.
- But two days × 142 problems = years. Velocity is mandatory.
- The **eject is the compromise**: look up the scaffold, build the structure yourself. You keep the derivation muscle while capping the clock.
- The goal is not finishing a PDF. It's surviving the room.

---

## Pace math

The 40-min flat estimate (≈95 hours) is the *floor* — it assumes one gear and no
studies. Your actual method runs slower and varies by gear, so budget by gear:

- ~**30–40 deep-gear** problems × ~2–4 h (incl. Socratic) and ~**100 drill-gear**
  × 20–40 min.
- Pass 1, two-gear, ~1.5–2 focused hours most days: **~3.5–5 months.**
- Single-gear / current studies-everywhere method: **9–12+ months**, higher
  burnout risk — not recommended.

### Realistic end-to-end (the honest version)

| Phase | Scope | Estimate |
|-------|-------|----------|
| P1, two-gear | all 150 | 3.5–5 months |
| P2 (spaced, mostly drill) | weak + 🧠 problems | +1.5–2 mo, overlapping |
| P3 (timed, interview sim) | full set, fast | +1 month |
| **Interview-ready** | — | **~6–7 months** |

Assumes consistency. The thing that blows this up is never the hard problems —
it's a missed week becoming a missed month. Lean on the cold re-derive log to pull
yourself back. Pick a cadence, hold it, log every session.