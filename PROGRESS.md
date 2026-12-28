# Progress & Weak-Pattern Index

<div align="center">

## `16 / 150` problems complete

`███░░░░░░░░░░░░░░░░░░░░░░░░░░░` **11%**

P1 · excludes bonus problems

</div>

```text
Arrays & Hashing       ██████████████████               9/9
Two Pointers           ████░░░░░░                       2/5
Sliding Window         ██░░░░░░░░░░                     1/6
Stack                  ░░░░░░░░░░░░░░                   0/7
Binary Search          ████████░░░░░░                   4/7
Linked List            ░░░░░░░░░░░░░░░░░░░░░░           0/11
Trees                  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   0/15
Heap / Priority Queue  ░░░░░░░░░░░░░░                   0/7
Backtracking           ░░░░░░░░░░░░░░░░░░               0/9
Tries                  ░░░░░░                           0/3
Graphs                 ░░░░░░░░░░░░░░░░░░░░░░░░░░       0/13
Advanced Graphs        ░░░░░░░░░░░░                     0/6
1-D DP                 ░░░░░░░░░░░░░░░░░░░░░░░░         0/12
2-D DP                 ░░░░░░░░░░░░░░░░░░░░░░           0/11
Greedy                 ░░░░░░░░░░░░░░░░                 0/8
Intervals              ░░░░░░░░░░░░                     0/6
Math & Geometry        ░░░░░░░░░░░░░░░░                 0/8
Bit Manipulation       ░░░░░░░░░░░░░░                   0/7
```

---

Tracking sheet for the [NeetCode 150 (echobash printable list)](https://github.com/echobash/neetcode-150-with-leetcode-question-numbers/blob/main/Neetcode_150_printable.pdf).
Patterns transfer between problems; this is how you find the patterns you keep missing.

**P1 / P2 / P3** — three passes over the set: ✅ done this pass · ⬜ not yet
**Solo?** how the latest attempt went — ✅ unaided · ⚠️ needed a hint · ❌ looked up the approach · _(blank = not logged)_
**🧠** in a Note marks a problem that earned a Socratic deep-dive (carries a reusable principle). Those go in the [Cold re-derive log](#cold-re-derive-log).

## Summary

| Pass | Done |
|------|------|
| P1 | 16 / 150 (+1 bonus outside the 150: LC 659) |
| P2 | 0 / 150 |
| P3 | 0 / 150 |

Topics live one-notebook-per-topic. Started: **Arrays & Hashing**, **Two Pointers**, **Sliding Window**, **Binary Search**, **Greedy** (bonus only).

## Arrays & Hashing

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 217 | Contains Duplicate | ✅ | ⬜ | ⬜ | Hashset / counting | Easy | | | Java |
| 242 | Valid Anagram | ✅ | ⬜ | ⬜ | Hashmap / counting | Easy | | | [big-O vs reality](notes/lc-242-big-o-vs-reality.md) |
| 1 | Two Sum | ✅ | ⬜ | ⬜ | Hashmap complement | Easy | | | |
| 49 | Group Anagrams | ✅ | ⬜ | ⬜ | Hashmap by signature | Medium | | | |
| 347 | Top K Frequent Elements | ✅ | ⬜ | ⬜ | Heap / Bucket Sort | Medium | | | heap variant (b) still todo |
| 271 | Encode and Decode Strings | ✅ | ⬜ | ⬜ | Length-prefix encoding | Medium | | | 🧠 [protocol design](coach/log/LC-271.md) — self-describing format |
| 238 | Product of Array Except Self | ✅ | ⬜ | ⬜ | Prefix / suffix products | Medium | | | |
| 36 | Valid Sudoku | ✅ | ⬜ | ⬜ | Hash sets per row, column, and sub-box | Medium | | | |
| 128 | Longest Consecutive Sequence | ✅ | ⬜ | ⬜ | Hash set run starts | Medium | | | 🧠 seed selection and integer bounds |

## Two Pointers

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 125 | Valid Palindrome | ✅ | ⬜ | ⬜ | Two pointers, skip non-alphanumeric | Easy | | | Java |
| 167 | Two Sum II Input Array Is Sorted | ✅ | ⬜ | ⬜ | Two pointers (opposite ends) | Medium | | | Java · variant (b) still todo |
| 15 | 3Sum | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 11 | Container With Most Water | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 42 | Trapping Rain Water | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Sliding Window

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 121 | Best Time to Buy And Sell Stock | ✅ | ⬜ | ⬜ | Running min / single pass | Easy | | | Java |
| 3 | Longest Substring Without Repeating Characters | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 424 | Longest Repeating Character Replacement | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 567 | Permutation In String | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 76 | Minimum Window Substring | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 239 | Sliding Window Maximum | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Stack

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 20 | Valid Parentheses | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 155 | Min Stack | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 150 | Evaluate Reverse Polish Notation | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 22 | Generate Parentheses | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 739 | Daily Temperatures | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 853 | Car Fleet | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 84 | Largest Rectangle In Histogram | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Binary Search

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 704 | Binary Search | ✅ | ⬜ | ⬜ | Binary search (iterative + recursive) | Easy | | | Java |
| 74 | Search a 2D Matrix | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 875 | Koko Eating Bananas | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 153 | Find Minimum In Rotated Sorted Array | ✅ | ⬜ | ⬜ | Binary search on rotated array | Medium | | | Java |
| 33 | Search In Rotated Sorted Array | ✅ | ⬜ | ⬜ | Find pivot + binary search | Medium | | | Java |
| 981 | Time Based Key Value Store | ✅ | ⬜ | ⬜ | HashMap + binary search on timestamp | Medium | | | Java |
| 4 | Median of Two Sorted Arrays | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Linked List

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 206 | Reverse Linked List | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 21 | Merge Two Sorted Lists | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 141 | Linked List Cycle | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 143 | Reorder List | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 19 | Remove Nth Node From End of List | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 138 | Copy List With Random Pointer | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 2 | Add Two Numbers | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 287 | Find The Duplicate Number | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 146 | LRU Cache | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 23 | Merge K Sorted Lists | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 25 | Reverse Nodes In K Group | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Trees

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 226 | Invert Binary Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 104 | Maximum Depth of Binary Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 543 | Diameter of Binary Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 110 | Balanced Binary Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 100 | Same Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 572 | Subtree of Another Tree | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 235 | Lowest Common Ancestor of a Binary Search Tree | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 102 | Binary Tree Level Order Traversal | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 199 | Binary Tree Right Side View | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 1448 | Count Good Nodes In Binary Tree | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 98 | Validate Binary Search Tree | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 230 | Kth Smallest Element In a Bst | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 105 | Construct Binary Tree From Preorder And Inorder Traversal | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 124 | Binary Tree Maximum Path Sum | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 297 | Serialize And Deserialize Binary Tree | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Heap / Priority Queue

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 703 | Kth Largest Element In a Stream | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 1046 | Last Stone Weight | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 973 | K Closest Points to Origin | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 215 | Kth Largest Element In An Array | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 621 | Task Scheduler | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 355 | Design Twitter | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 295 | Find Median From Data Stream | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Backtracking

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 78 | Subsets | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 39 | Combination Sum | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 40 | Combination Sum II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 46 | Permutations | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 90 | Subsets II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 79 | Word Search | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 131 | Palindrome Partitioning | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 17 | Letter Combinations of a Phone Number | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 51 | N Queens | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Tries

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 208 | Implement Trie Prefix Tree | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 211 | Design Add And Search Words Data Structure | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 212 | Word Search II | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Graphs

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 200 | Number of Islands | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 133 | Clone Graph | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 695 | Max Area of Island | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 417 | Pacific Atlantic Water Flow | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 130 | Surrounded Regions | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 994 | Rotting Oranges | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 286 | Walls And Gates | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 207 | Course Schedule | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 210 | Course Schedule II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 684 | Redundant Connection | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 323 | Number of Connected Components In An Undirected Graph | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 261 | Graph Valid Tree | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 127 | Word Ladder | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Advanced Graphs

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 743 | Network Delay Time | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 332 | Reconstruct Itinerary | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 1584 | Min Cost to Connect All Points | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 778 | Swim In Rising Water | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 269 | Alien Dictionary | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 787 | Cheapest Flights Within K Stops | ⬜ | ⬜ | ⬜ | | Medium | | | |

## 1-D DP

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 70 | Climbing Stairs | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 746 | Min Cost Climbing Stairs | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 198 | House Robber | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 213 | House Robber II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 5 | Longest Palindromic Substring | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 647 | Palindromic Substrings | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 91 | Decode Ways | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 322 | Coin Change | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 152 | Maximum Product Subarray | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 139 | Word Break | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 300 | Longest Increasing Subsequence | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 416 | Partition Equal Subset Sum | ⬜ | ⬜ | ⬜ | | Medium | | | |

## 2-D DP

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 62 | Unique Paths | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 1143 | Longest Common Subsequence | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 309 | Best Time to Buy And Sell Stock With Cooldown | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 518 | Coin Change II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 494 | Target Sum | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 97 | Interleaving String | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 329 | Longest Increasing Path In a Matrix | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 115 | Distinct Subsequences | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 72 | Edit Distance | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 312 | Burst Balloons | ⬜ | ⬜ | ⬜ | | Hard | | | |
| 10 | Regular Expression Matching | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Greedy

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 53 | Maximum Subarray | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 55 | Jump Game | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 45 | Jump Game II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 134 | Gas Station | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 846 | Hand of Straights | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 1899 | Merge Triplets to Form Target Triplet | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 763 | Partition Labels | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 678 | Valid Parenthesis String | ⬜ | ⬜ | ⬜ | | Medium | | | |

**Bonus — outside the NeetCode 150** (not counted in the Summary totals):

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 659 | Split Array into Consecutive Subsequences | ✅ | ⬜ | ⬜ | Greedy: freq + need counting | Medium | | | 🧠 [greedy invariants](coach/log/LC-659.md) — sibling of LC 846 |

## Intervals

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 57 | Insert Interval | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 56 | Merge Intervals | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 435 | Non Overlapping Intervals | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 252 | Meeting Rooms | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 253 | Meeting Rooms II | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 1851 | Minimum Interval to Include Each Query | ⬜ | ⬜ | ⬜ | | Hard | | | |

## Math & Geometry

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 48 | Rotate Image | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 54 | Spiral Matrix | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 73 | Set Matrix Zeroes | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 202 | Happy Number | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 66 | Plus One | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 50 | Pow(x, n) | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 43 | Multiply Strings | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 2013 | Detect Squares | ⬜ | ⬜ | ⬜ | | Medium | | | |

## Bit Manipulation

| LC# | Title | P1 | P2 | P3 | Pattern | Diff | Solo? | Time | Note |
|-----|-------|----|----|----|---------|------|-------|------|------|
| 136 | Single Number | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 191 | Number of 1 Bits | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 338 | Counting Bits | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 190 | Reverse Bits | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 268 | Missing Number | ⬜ | ⬜ | ⬜ | | Easy | | | |
| 371 | Sum of Two Integers | ⬜ | ⬜ | ⬜ | | Medium | | | |
| 7 | Reverse Integer | ⬜ | ⬜ | ⬜ | | Medium | | | |

## Cold re-derive log

The real test of a deep-dive isn't the session — it's whether you can rebuild it
cold, days later, with no notes. Every 🧠 problem lands here. Re-derive from a
blank editor on/after the **Due** date.

**Result** — ✅ clean (rebuilt unaided) · ⚠️ partial (stalled, recovered) · ❌ blanked (re-study + reset Due)

| LC# | Title | Deep-dive | Due | Result |
|-----|-------|-----------|-----|--------|
| 659 | Split Array into Consecutive Subsequences | 2026-06-24 | 2026-07-01 | ⬜ |
| 271 | Encode and Decode Strings | 2026-06-25 | 2026-07-02 | ⬜ |
| 128 | Longest Consecutive Sequence | 2026-09-16 | 2026-09-23 | ⬜ |

## Weak patterns to drill

Update after each session. Move a pattern here the moment a problem needs ⚠️/❌.

- _(none yet — fill in as you go)_

## How to use

- **P1 / P2 / P3** are your three passes: tick ✅ in the active pass when a worked
  solution lives in a topic notebook.
- **Solo?** is your honest signal for the latest attempt — leave blank until
  you've actually attempted it.
- Fill **Pattern** when you solve it, so repeats become visible.
- When a pattern collects ⚠️/❌ rows, add it to **Weak patterns** and re-drill a
  fresh problem of that pattern before moving on.
- Link the `notes/` write-up whenever a problem teaches something non-obvious.
- Mark a Note with **🧠** when a problem earned a real Socratic deep-dive (it
  carried a reusable principle, not just a pattern drill). Add it to the **Cold
  re-derive log** with a Due date one week out.
- On/after a **Due** date, re-derive that problem from a blank editor — no notes.
  Log the result; ❌ means re-study and push Due out again. This, not the
  original session, is the proof it stuck.
- Bump the per-pass **Summary** counts as you go.

> Source: echobash NeetCode 150 printable PDF (146 rows). Its 2-D DP section is
> trimmed, so this tracker includes the four standard NeetCode extras — Distinct
> Subsequences (115), Edit Distance (72), Burst Balloons (312), and Regular
> Expression Matching (10) — for the full 150.
