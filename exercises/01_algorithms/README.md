# Algorithms: how to approach an interview coding problem

LeetCode-style problems grouped by pattern, one folder per pattern, each with its own guide (`README.md`).
This page covers what is common to all of them: a step-by-step method with what to *say* at each step, a
Big-O cheat sheet, a table for recognising which pattern a problem needs, and a suggested order.

```bash
python gym.py list alg          # all algorithm exercises with status
python gym.py start alg02       # read the problem, start the clock
python gym.py test alg02        # run the tests on your attempt
python gym.py hint alg02        # one hint at a time
python gym.py review            # what to redo today (spaced repetition)
python gym.py mock              # a timed mock round
```

---

## 1. The method: seven steps, out loud

In a 45-minute round you usually get one medium problem (sometimes two, or one with a follow-up). The
interviewer scores four things: **communication**, **problem solving**, **code quality** and
**verification**. A correct solution typed in silence scores worse than a slightly slower one explained
clearly. Rough timings are for a 45-minute round.

### Step 1. Clarify (2 to 3 min)

Restate the problem in your own words and pin down the input and output. Ask about:

- sizes and ranges (n up to? values up to? negatives? zeros?), since they decide the target complexity;
- edge cases: empty input, one element, duplicates, ties, "what if there is no answer?";
- whether the input is sorted, and whether you may modify it;
- the exact output format (indices or values? 0- or 1-based? any order?).

> "So I get a list of integers, possibly negative, up to 10^5 of them, and I return the indices of two
> elements that sum to the target. Can there be several valid pairs, or exactly one? Can I use the same
> element twice?"

### Step 2. Examples (2 min)

Write one small, typical example and one edge case, and work out the expected output by hand. This
catches misunderstandings early and gives you test cases for step 6.

> "Let me take `[3, 1, 3, 2]` with target 5. The pairs are (3, 2) at indices (0, 3) and (2, 3)..."

### Step 3. Brute force (1 to 2 min)

State the obvious solution and its complexity. Do not code it unless asked. It shows you can always
produce *something*, and it defines what you are improving.

> "The straightforward approach tries every pair: O(n^2) time, O(1) space. With n = 10^5 that is 10^10
> operations, too slow, so let me look for something better."

### Step 4. Optimise (5 to 10 min)

Find the **bottleneck**: the work the brute force repeats. Then reach for a tool that removes it (section 3):
a hash map to replace a search, sorting to enable two pointers or binary search, a running aggregate to
avoid recomputation, a heap for repeated minimums. Before coding, state the idea and its complexity and get
a nod.

> "For each element I am searching the whole list for its complement. If I keep a dict from value to index
> of what I have already seen, each lookup is O(1), so the whole thing is O(n) time and O(n) space. Does that
> sound good before I code it?"

If you are stuck: solve a smaller or special case (sorted input? all positive? k = 1?), or think about what
the answer looks like and work backwards. Saying "I'm considering X; it fails because Y" is progress.

### Step 5. Code (10 to 15 min)

Clear names (`seen`, `lo`, `hi`, `best`), small helpers, no clever one-liners you would have to debug.
Keep talking, but about intent, not syntax ("now I handle the case where..."). If an edge case would derail
you, leave a comment and come back.

### Step 6. Test by hand (3 to 5 min)

Trace your step-2 example through **your code**, not through your idea, tracking variable values line by
line. Then the edge cases (empty, one element, duplicates). Most bugs are found here: off-by-one,
a pointer that never moves, an update in the wrong order.

> "Let me trace `[3, 1, 3, 2]`, target 5. i = 0: seen is empty, store 3 -> 0. i = 1: 5 - 1 = 4, not seen..."

### Step 7. Complexity (1 min)

Give time and space, and justify them in one sentence. If a loop is nested but the total work is bounded,
say why (amortised argument).

> "O(n) time: one pass with O(1) dict operations. O(n) space for the dict in the worst case."

Then expect follow-ups: "what if the input is sorted / streamed / too big for memory / has duplicates?"
Each exercise's Notes lists the usual ones.

---

## 2. Big-O cheat sheet

### What input size allows which complexity

CPython does roughly 10^7 simple operations per second. Aim for well under a second.

| n up to | Target | Typical approach |
|---|---|---|
| 10 | O(n!) | permutations, brute force |
| 20 | O(2^n · n) | subsets, bitmask DP, backtracking |
| 500 | O(n^3) | triple loops, interval DP |
| 5 000 | O(n^2) | double loops, 2-D DP |
| 10^5 to 10^6 | O(n log n) or O(n) | sorting, heaps, binary search, hashing, two pointers, sliding window |
| 10^9 and more | O(log n) or O(1) | binary search on the answer, maths |

The constraint is often the biggest hint in the statement.

### Costs to know without thinking

| Operation | Cost |
|---|---|
| sort | O(n log n) |
| hash map / set lookup, insert | O(1) average |
| heap push / pop | O(log n); heapify O(n) |
| binary search | O(log n) |
| BFS / DFS on a graph | O(V + E) |
| memoised recursion | (number of states) × (work per state) |
| backtracking | roughly (branching factor)^(depth) × (work per leaf) |
| building all subsets / permutations | O(2^n · n) / O(n! · n) |
| string concatenation in a loop | O(n^2) worst case; use `''.join` |

### Rules of thumb

- **Nested loops are not automatically O(n^2).** If each element enters and leaves a structure at most once
  (sliding window, monotonic stack, alg07), the total is O(n). Say "amortised" and explain the bound.
- **Space counts recursion depth** (O(h) for a tree of height h) but usually not the output.
- **Sorting the input** costs O(n log n) and destroys the original indices; keep `(value, index)` pairs if
  you need them.
- **Hidden O(n) operations** in loops: `x in list`, `list.pop(0)`, slicing, `min`/`max`/`sum` of a list
  (see py13).

---

## 3. Pattern recognition: if you see X, think Y

| If the problem says or needs... | Think | Folder |
|---|---|---|
| "have I seen this before?", counting, grouping, a pair with a given sum, O(n) on unsorted data | hash map / set | `01_arrays_hashing` |
| sum of a contiguous range, "subarray sums to k" | prefix sums (+ a hash map) | `01_arrays_hashing` |
| sorted array, pairs or triplets, palindromes, "from both ends", in-place removal, O(1) extra space | two pointers | `02_two_pointers` |
| longest / shortest contiguous subarray or substring satisfying a condition, "at most k distinct" | sliding window | `03_sliding_window` |
| matching brackets, undo, nested structure, "next greater / smaller element" | stack / monotonic stack | `04_stack` |
| sorted data, "minimum X such that ...", a yes/no condition that flips once, O(log n) | binary search (on the index or on the answer) | `05_binary_search` |
| reverse, find the middle, detect a cycle, merge lists | pointer rewiring, fast/slow pointers | `06_linked_lists` |
| hierarchies, depth, paths, ancestors, BST order | recursive DFS, BFS by level | `07_trees` |
| top k, k-th largest, running median, merge k sorted, "next event" | heap | `08_heaps` |
| overlapping ranges, meetings, calendars, merging | sort by start, then sweep | `09_intervals` |
| grid of cells, connectivity, islands, shortest path, prerequisites / ordering | BFS, DFS, topological sort, union-find, Dijkstra | `10_graphs` |
| "all combinations / permutations / subsets", placing items under constraints, n <= 20 | backtracking | `11_backtracking` |
| "number of ways", "minimum cost", "can you reach", choices that overlap | dynamic programming (recursion + cache, then bottom-up) | `12_dynamic_programming` |
| a locally best choice that is provably safe, prefix lookups over many words, matrix walks, XOR / masks | greedy, trie, matrix traversal, bit manipulation | `13_greedy_trie_matrix_bits` |

Two meta-rules. **If brute force is O(n^2) over pairs**, ask whether a hash map (unsorted) or two pointers
(sorted) removes the inner loop. **If you need the best over many overlapping choices**, ask whether the
problem has optimal substructure (DP) or a greedy exchange argument.

---

## 4. Suggested order for a beginner

1. **`00_python_warmups`** first (py01 to py14, about 3 hours). It makes the idioms automatic so your attention
   goes to the algorithm. At minimum do py01, py02, py05, py06, py11, py12, py13.
2. **`01_arrays_hashing`**, then **`02_two_pointers`**: the two moves behind most "optimise the brute force" steps.
3. **`03_sliding_window`** (two pointers with a condition), **`04_stack`**, **`05_binary_search`**.
4. **`06_linked_lists`** and **`07_trees`**: pointer manipulation and recursion. Trees are the gateway to graphs.
5. **`08_heaps`** and **`09_intervals`**.
6. **`10_graphs`**, then **`11_backtracking`**, then **`12_dynamic_programming`** (hardest; do it after
   recursion feels natural).
7. **`13_greedy_trie_matrix_bits`**: a mixed bag; good for variety once the core patterns are solid.

Within a folder, go from easy to hard (each guide lists its exercises in that order). Save "hard" problems
for a second pass.

How to practise:

- **Timebox.** Aim for the target minutes. At 1.5× the target, take a hint (`gym.py hint`); after the last
  hint and 10 more minutes, read the solution, close it, and write it again from scratch.
- **Talk out loud**, even alone. It feels silly and it is the single most transferable habit.
- **Write the complexity** as a comment above your function before running the tests.
- **Read the Notes** after every pass (`gym.py solution ID`): follow-up questions and pitfalls live there.
- **Redo** solved problems after a few days, then a week (`gym.py review`). Recognising a pattern quickly
  matters more than having seen many problems once.
- After groups 01 to 07, start doing **`gym.py mock`** rounds under time pressure.

---

## 5. NeetCode's Blind 75 list, mapped to the gym

NeetCode's 75-problem list is the Blind 75 (its public data flags 76 problems). Every one is now covered: by an
exercise, or as a follow-up worked through in an exercise's Notes (marked *Notes*: write those out once after
passing the exercise). LeetCode 252, 253, 261, 269, 271 and 323 are LeetCode Premium; NeetCode hosts free versions.

| NeetCode group | LeetCode number → gym exercise |
|---|---|
| Arrays & hashing | 217 alg02 · 242 alg03 · 1 alg01 · 49 alg04 · 347 alg05 · 238 alg06 · 271 alg84 · 128 alg07 |
| Two pointers | 125 alg09 *Notes* · 15 alg11 · 11 alg12 |
| Sliding window | 121 alg14 · 3 alg15 · 424 alg16 · 76 alg17 |
| Stack | 20 alg19 |
| Binary search | 153 alg28 · 33 alg27 |
| Linked list | 206 alg31 · 21 alg32 · 143 alg85 · 19 alg34 · 141 alg33 · 23 alg36 |
| Trees | 226 alg38 · 104 alg37 · 100 and 572 alg86 · 235 alg43 *Notes* · 102 alg40 · 98 alg42 · 230 alg44 · 105 alg46 *Notes* · 124 alg39 *Notes* · 297 alg46 |
| Tries | 208 alg78 · 211 alg78 *Notes* · 212 alg65 and alg78 *Notes* |
| Heap / priority queue | 295 alg49 |
| Backtracking | 39 alg64 · 79 alg65 · 17 alg66 |
| Graphs | 200 alg54 · 133 alg55 · 417 alg87 · 207 alg56 · 323 and 261 alg88 |
| Advanced graphs | 269 alg89 |
| 1-D dynamic programming | 70 alg67 · 198 alg68 · 213 alg68 *Notes* · 5 and 647 alg90 · 91 alg91 · 322 alg69 · 152 alg76 *Notes* · 139 alg72 · 300 alg70 |
| 2-D dynamic programming | 62 alg73 (with obstacles) · 1143 alg71 |
| Greedy | 53 alg76 · 55 alg77 |
| Intervals | 57 alg51 · 56 alg50 · 435 alg50 *Notes* · 252 alg52 *Notes* · 253 alg52 |
| Math & geometry | 48 alg79 · 54 alg80 · 73 alg92 |
| Bit manipulation | 191 alg81 *Notes* · 338 alg81 · 190 alg93 · 268 alg81 *Notes* · 371 alg93 |

The gym also has 30 problems that are not on this list (alg08, alg10, alg13, alg18, alg20 to alg26, alg29,
alg30, alg35, alg41, alg45, alg47, alg48, alg53, alg57 to alg63, alg74, alg75, alg82, alg83): mostly common
Meta-style mediums and classic hards. A natural next list after this one is the NeetCode 150.
