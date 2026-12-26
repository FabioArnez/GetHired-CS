# 12 · Dynamic programming

Dynamic programming (DP) is **recursion plus reuse**. You write the answer to a problem in terms of
answers to smaller versions of the same problem; when the plain recursion would ask the same
smaller question many times, you store each answer once and look it up afterwards.

Two properties make it work:

* **Optimal substructure**: the answer for a state is built from the answers for smaller states
  (the best path to a cell extends the best path to one of its neighbours).
* **Overlapping subproblems**: the recursion reaches the same state along many different routes,
  so storing answers turns exponential time into (number of states) x (cost per state).

If you know reinforcement learning or control, you already know DP. The Bellman equation
`V(s) = max_a [ r(s, a) + V(s') ]` is a DP transition; solving a finite-horizon problem by backward
induction is a bottom-up table. In general, the states are the nodes of a DAG, the transitions are
its edges, and the evaluation order is a topological order. Every exercise here is a shortest,
longest or counting path problem on such a DAG.

## Recognise it

Signals in the question:

* It asks for an **optimum** (min / max), a **count** (number of ways) or **feasibility** (yes / no),
  not for the list of all solutions. Listing all solutions is backtracking (group 11).
* The input is processed through a sequence of **choices**: take or skip an item, which coin comes
  last, match or skip a character, move right or down.
* The natural sub-questions are indexed by **small integers**: a prefix length i, a pair (i, j) of
  prefix lengths, a remaining amount, a grid cell.
* **Greedy fails** on a small counterexample (coins [1, 3, 4] with amount 6: greedy 4 + 1 + 1, optimum
  3 + 3).

Signals in the constraints:

| Constraint | Typical DP |
|---|---|
| n <= 10^5 | O(n) or O(n log n): 1-D state with O(1) transition |
| n <= 2000 to 5000 | O(n^2): dp[i] with a loop over j < i, or dp[i][j] |
| len(a) * len(b) <= ~10^7 | two-prefix table dp[i][j] |
| target / amount <= 10^4 | table over amounts (pseudo-polynomial) |
| n <= 20 | bitmask over subsets, 2^n states |

A reliable test: **write the brute-force recursion first.** If its arguments are a few integers and
you can find two different call paths that reach the same arguments, it is a DP.

## The four decisions (say them before you code)

1. **State.** What does `dp[...]` mean, in one precise sentence? "dp[i] = the best total using
   houses 0..i-1 only." Vague states are the main source of wrong DPs.
2. **Transition.** How is `dp[state]` computed from smaller states? Almost always: **look at the last
   choice.** The last move into a cell came from above or from the left; the last coin was some c;
   the last characters either match or do not.
3. **Base cases.** The smallest states, answered directly (empty prefix, amount 0, the start cell),
   and the value that marks an impossible state (0 ways, +inf cost, False).
4. **Evaluation order and answer.** Compute every state after the states it reads; say where the
   answer lives (`dp[n]`, `dp[n][m]`, or `max(dp)` when the state is "ending exactly at i").

Then the complexity is (number of states) x (work per transition), and the memory is the number of
states, often reducible (see stage 4 below).

## Worked example: minimum path sum, from recursion to one row

*Problem.* `grid` is a rectangle of non-negative costs. Walk from the top-left cell to the
bottom-right cell, moving only right or down. Return the smallest total cost of the cells you visit
(both ends included).

```
grid = [[2, 1, 4],
        [3, 8, 1],
        [5, 2, 1]]          answer 9: right, right, down, down  (2 + 1 + 4 + 1 + 1)
```

**The four decisions.**

* State: `best(r, c)` = minimum cost of a path from (0, 0) to (r, c), including both cells.
* Transition: the last move into (r, c) came from above or from the left, so
  `best(r, c) = grid[r][c] + min(best(r - 1, c), best(r, c - 1))`, using only neighbours inside the grid.
* Base case: `best(0, 0) = grid[0][0]`.
* Order: row by row, left to right (both neighbours come earlier). Answer: `best(R - 1, C - 1)`.

### Stage 1: plain recursion (correct, exponential)

```python
def min_path_sum(grid):
    R, C = len(grid), len(grid[0])

    def best(r, c):
        if r == 0 and c == 0:
            return grid[0][0]
        options = []
        if r > 0:
            options.append(best(r - 1, c))   # came from above
        if c > 0:
            options.append(best(r, c - 1))   # came from the left
        return grid[r][c] + min(options)

    return best(R - 1, C - 1)
```

This re-solves `best(r, c)` once for every path that reaches it: about C(R + C - 2, R - 1) calls, which
is 3.5 x 10^10 for a 20 x 20 grid. Always say this version out loud first: it pins down the
recurrence, and the next two steps are mechanical.

### Stage 2: memoisation (top-down DP), one line

```python
from functools import cache

def min_path_sum(grid):
    R, C = len(grid), len(grid[0])

    @cache                                 # each (r, c) is computed once, then looked up
    def best(r, c):
        ...                                # unchanged body

    return best(R - 1, C - 1)
```

Now there are R x C states with O(1) work each: O(R * C) time and memory. Three Python details:

* Define the cached function **inside** the solver, so the cache belongs to one call and is thrown
  away afterwards (a module-level `@cache` keeps stale answers from a previous grid).
* The arguments must be hashable: pass indices, not lists (the function closes over `grid`).
* The recursion depth equals the length of the longest chain of calls (here R + C). Python's limit
  is about 1000 frames, so a 1-D DP over 10^5 elements raises `RecursionError`. The tests of alg68
  and alg69 use such sizes on purpose. `sys.setrecursionlimit` is a patch, not a fix.

### Stage 3: bottom-up table

Replace the recursion by a loop that fills the states in dependency order:

```python
def min_path_sum(grid):
    R, C = len(grid), len(grid[0])
    best = [[0] * C for _ in range(R)]     # NOT [[0] * C] * R: that repeats ONE row object R times
    for r in range(R):
        for c in range(C):
            if r == 0 and c == 0:
                best[r][c] = grid[0][0]
            elif r == 0:
                best[r][c] = grid[r][c] + best[r][c - 1]          # first row: only from the left
            elif c == 0:
                best[r][c] = grid[r][c] + best[r - 1][c]          # first column: only from above
            else:
                best[r][c] = grid[r][c] + min(best[r - 1][c], best[r][c - 1])
    return best[R - 1][C - 1]
```

Fill it by hand on the example; interviewers love to see this:

```
grid        best
2 1 4       2   3   7
3 8 1       5  11   8
5 2 1      10  12   9   <- answer
```

To recover the path itself, keep this table and walk back from the bottom-right corner, each time
stepping to the neighbour (above or left) whose value produced the current one.

### Stage 4: rolling array (O(C) memory)

Row r only reads row r - 1 and the part of row r already computed. So keep **one** row and
overwrite it in place: before `row[c]` is overwritten it still holds the value from above, and
`row[c - 1]` already holds the new value to the left.

```python
def min_path_sum(grid):
    R, C = len(grid), len(grid[0])
    INF = float("inf")
    row = [INF] * C                        # "row -1" does not exist: infinitely expensive...
    row[0] = 0                             # ...except the entry that lets best(0, 0) = grid[0][0]
    for r in range(R):
        for c in range(C):
            above = row[c]                 # still the previous row's value
            left = row[c - 1] if c > 0 else INF
            row[c] = grid[r][c] + min(above, left)
    return row[C - 1]
```

The same move gives O(1) memory for Climbing Stairs and House Robber (two variables), O(amount) for
knapsacks, and two rows for LCS and Edit Distance. When a state also reads its **upper-left
diagonal** (LCS, Edit Distance), a single row would already have overwritten it: keep two rows
(`prev`, `cur`), or save the diagonal in a variable before overwriting. Give up the rolling array
when you must reconstruct the solution (you need the full table), and say that trade-off out loud.

## Common state shapes

| State | Meaning | Exercises |
|---|---|---|
| `dp[i]`, prefixes | best / count / feasible for the first i elements | alg67, alg68, alg72 |
| `dp[i]`, "ending at i" | best subsequence or subarray that ends exactly at i; answer = `max(dp)` | alg70 (and Kadane, alg76) |
| `dp[a]`, amounts | best for total exactly a; items reusable | alg69 |
| `dp[i][s]` rolled to `dp[s]` | 0/1 knapsack: first i items, sum s | alg75 |
| `dp[i][j]`, two prefixes | `a[:i]` against `b[:j]`, with a row and column for the empty prefix | alg71, alg74 |
| `dp[r][c]`, grid cells | everything that flows into a cell | alg73, the worked example |
| `dp[i][j]`, intervals | the substring `s[i..j]`; fill by increasing length | palindromes, matrix-chain order |
| `dp[mask]`, subsets | which of n <= 20 items are used | travelling salesman (Held-Karp) |

## Loop order is part of the recurrence: two classic traps

**0/1 versus unbounded knapsack.** With a single array `reach[s]` (or `best[s]`), the direction of
the inner loop decides whether an item can be used again:

```python
for x in items:
    for s in range(target, x - 1, -1):    # DOWNWARD: reach[s - x] is still the old value -> each item once (alg75)
        reach[s] = reach[s] or reach[s - x]

for x in items:
    for s in range(x, target + 1):        # UPWARD: reach[s - x] may already include x -> unlimited reuse (alg69)
        reach[s] = reach[s] or reach[s - x]
```

**Counting combinations versus sequences.** With coins {1, 2} and amount 3 there are 2 multisets
({1, 1, 1}, {1, 2}) but 3 ordered sequences (1+1+1, 1+2, 2+1):

```python
ways = [1] + [0] * amount
for c in coins:                           # coins OUTSIDE: each multiset counted once -> 2
    for a in range(c, amount + 1):
        ways[a] += ways[a - c]

ways = [1] + [0] * amount
for a in range(1, amount + 1):            # amounts OUTSIDE: every order counted -> 3 (like alg67)
    for c in coins:
        if c <= a:
            ways[a] += ways[a - c]
```

## Base cases and sentinels

| Kind of DP | Base case | Impossible state |
|---|---|---|
| Count | `dp[empty] = 1` (one way to do nothing) | 0 |
| Minimum | `dp[empty] = 0` | `float("inf")`, or a safe bound such as `amount + 1`; convert to -1 at the end |
| Maximum | `dp[empty] = 0` | `-inf` |
| Feasibility | `dp[empty] = True` | False |
| Two sequences | row 0 and column 0 = the empty prefix (0 for LCS; i and j for edit distance) | |

## Templates

Top-down:

```python
from functools import cache

def solve(data):
    @cache
    def f(i, j):                          # the state is the arguments (ints, tuples, strings)
        if BASE_CASE:
            return BASE_VALUE
        return COMBINE(f(SMALLER_1), f(SMALLER_2))      # min / max / sum / any over the last choice
    return f(START_I, START_J)
```

Bottom-up over two prefixes (padded table: index 0 means "empty prefix"):

```python
n, m = len(a), len(b)
dp = [[0] * (m + 1) for _ in range(n + 1)]
for i in range(n + 1):
    dp[i][0] = BASE_ROW(i)
for j in range(m + 1):
    dp[0][j] = BASE_COL(j)
for i in range(1, n + 1):
    for j in range(1, m + 1):
        # the current elements are a[i - 1] and b[j - 1]: the table is shifted by one
        dp[i][j] = TRANSITION(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
return dp[n][m]
```

Two rows instead of the full table:

```python
prev = [BASE_ROW_0(j) for j in range(m + 1)]
for i in range(1, n + 1):
    cur = [BASE_COL(i)] + [0] * m
    for j in range(1, m + 1):
        cur[j] = TRANSITION(prev[j - 1], prev[j], cur[j - 1])
    prev = cur
return prev[m]
```

## Common bugs

1. `[[0] * m] * n`: n references to one row. Use a comprehension.
2. Off-by-one between table indices (i, j) and element indices (i - 1, j - 1) in padded tables.
3. Wrong sentinel: 0 as "impossible" in a min-DP, or returning the sentinel instead of -1.
4. Wrong loop direction (knapsack) or loop nesting (counting), see the traps above.
5. Answer in the wrong place: `dp[n - 1]` instead of `dp[n]`, or `dp[-1]` instead of `max(dp)` for
   "ending at i" states (alg70).
6. Top-down pitfalls: `RecursionError` on deep inputs, unhashable list arguments, a module-level
   cache reused across calls.
7. Writing into the input to save memory when the statement says not to.
8. Forgetting the empty input (`[]`, `""`, amount 0).

## How to talk through a DP in an interview

1. **Brute force first.** "At each step I choose X or Y; the recursion tries both." Give its
   exponential cost.
2. **Point at the overlap.** "The call best(2, 3) is reached from many paths, and its answer does
   not depend on how I got there, so I can store it."
3. **Define the state in one sentence**, with exact indices ("the first i characters").
4. **Derive the transition from the last choice**, and justify each term.
5. **Base cases and impossible states.**
6. **Order and answer location.** "Row by row, since each cell reads above and left; the answer is
   in the bottom-right corner."
7. **Complexity**: states x transition cost, then memory.
8. **Fill a tiny table by hand** on the example before running anything. It catches most off-by-one
   errors and shows the interviewer you understand the recurrence.
9. **Offer the improvements**: the rolling array for memory, reconstruction of the solution, and
   (when relevant) a faster idea (binary search in LIS, bitsets in subset sum).

Top-down with `@cache` is a perfectly acceptable first answer; be ready to convert it to bottom-up
when asked, and explain why (recursion depth, constant factors, the option of rolling arrays).

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg67 | Climbing Stairs | the whole path: recursion, memo, table, two variables |
| alg68 | House Robber | a max over take / skip; forced bottom-up (10^5 houses) |
| alg91 | Decode Ways | climbing stairs with validity checks; zeros are the whole difficulty |
| alg73 | Unique Paths with Obstacles | 2-D grid counting; blocked cells as base cases |
| alg69 | Coin Change | min over choices, +inf sentinel, why greedy fails |
| alg72 | Word Break | feasibility over prefixes; exponential trap without memo |
| alg90 | Palindromic Substrings: Count and Longest | expand around 2n - 1 centres, or an interval table |
| alg71 | Longest Common Subsequence | the padded two-prefix table |
| alg74 | Edit Distance | three operations; WER / CER in speech and text evaluation |
| alg75 | Partition Equal Subset Sum | 0/1 knapsack, the downward loop, the bitset trick |
| alg70 | Longest Increasing Subsequence | "ending at i" states, then O(n log n) with binary search |
