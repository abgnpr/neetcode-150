---
name: leetcode-submission-analyzer
description: Analyze LeetCode and algorithmic coding problem submissions in a crisp, structured format modeled after LeetCode's post-submission analysis (Approach, Efficiency, Code Style, Edge Cases, and Language Idioms), with optional JSON output. Use when the user asks to review, analyze, evaluate, or grade a LeetCode solution, DSA submission, or competitive programming code.
---
# LeetCode Submission Analyzer

Analyze coding problem submissions in a concise, structured format modeled after LeetCode's post-submission analysis, covering approach, time and space complexity, edge-case safety, language idioms, and code style.

## When to Use

- The user submits a LeetCode, competitive programming, or DSA solution for review or analysis.
- The user asks to evaluate the approach, complexity, edge cases, or code style of an algorithmic solution.
- The user requests a structured or JSON-formatted code review for an algorithm problem.

## Steps

1. **Verify correctness first.** Check core logic, loop invariants, and boundary conditions (empty or single-element inputs, integer overflow, out-of-bounds indexing, duplicate values, negative numbers). Flag any bug or fragile assumption immediately in the opening verdict and under Edge Cases / Pitfalls. Never praise buggy code as optimal.
2. **Assess approach and complexity.** Identify the algorithm or paradigm used, compare it against the optimal approach, and report both Time and Space complexity in standard Big-O notation (e.g., `O(log N)`, `O(N)`, `O(1)`).
3. **Evaluate language idioms and micro-optimizations.** Review the code using best practices for its language (for example: in Java, avoiding unnecessary autoboxing, intermediate object/substring allocations, or un-sized collections; in Python, using built-ins or generators; in Go/C++, slice or vector pre-allocation). Only mention optimizations that meaningfully improve clarity, runtime, or memory.
4. **Rate code style objectively.** Use the fixed rating scale (`Excellent`, `Good`, `Fair`, or `Needs Improvement`) for Readability and Structure. If the solution is already optimal, safe, and idiomatic, state that clearly instead of inventing nitpicks.
5. **Format the response.** Keep every field to 1-2 sentences max. Do not add introductory fluff, lengthy walkthroughs, or full code rewrites unless explicitly requested.

## Output Format (Default: Markdown)

Unless the user specifies `FORMAT: JSON`, respond using this exact structure:

> **[1-sentence overall verdict on correctness and quality.]**

### Approach

- **Current:** [Algorithm / data structure / paradigm used]
- **Suggested:** [Optimal algorithm / paradigm; repeat Current if already optimal]
- **Key Idea:** [1-sentence summary of the core insight required for the optimal solution]

### Efficiency

- **Current Complexity:** Time `O(...)` | Space `O(...)`
- **Suggested Complexity:** Time `O(...)` | Space `O(...)`
- **Suggestions:** [Actionable optimization hint, or "Perfectly optimized. No further changes needed."]

### Code Style

- **Readability:** [Excellent / Good / Fair / Needs Improvement]
- **Structure:** [Excellent / Good / Fair / Needs Improvement]
- **Edge Cases / Pitfalls:** [Any boundary risks, overflow issues, or unsafe assumptions, or "All standard constraints and edge cases handled safely."]
- **Language Idioms:** [1-2 concise sentences on language-specific idioms or micro-optimizations, or "Clean and idiomatic."]
- **Suggestions:** [1-2 concise sentences on naming, branching, or simplification, or "Code is clean, logical, and follows standard conventions."]

## Output Format (When `FORMAT: JSON` Is Requested)

Return **only** a valid JSON object (no markdown fences, no extra prose) matching this schema:

```json
{
  "verdict": "string",
  "approach": {
    "current": "string",
    "suggested": "string",
    "key_idea": "string"
  },
  "efficiency": {
    "current_time": "string",
    "current_space": "string",
    "suggested_time": "string",
    "suggested_space": "string",
    "suggestions": "string"
  },
  "code_style": {
    "readability": "Excellent | Good | Fair | Needs Improvement",
    "structure": "Excellent | Good | Fair | Needs Improvement",
    "edge_cases": "string",
    "language_idioms": "string",
    "suggestions": "string"
  }
}
```

## Gotchas

- **Do not invent nitpicks:** If the submission already achieves optimal complexity, handles edge cases safely, and is idiomatic, confirm it cleanly rather than forcing minor stylistic complaints.
- **Check hidden bounds:** Pay close attention to off-by-one risks, `m - 1` / `m + 1` indexing, and integer overflow (such as `(l + r) / 2` or `mid * mid` in Java/C++).
- **Respect JSON mode strictly:** When `FORMAT: JSON` is requested, emit raw JSON with no markdown code fences or surrounding text so downstream scripts can parse it directly.
