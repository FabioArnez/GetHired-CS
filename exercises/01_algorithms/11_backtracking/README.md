# 11 · Backtracking

Backtracking is depth-first search over a tree of partial solutions. You build a solution one
choice at a time, recurse, and **undo the choice** before trying the next one. It is how you
enumerate subsets, permutations and combinations, and how you search for a path or placement
that satisfies constraints (word search, N-queens, sudoku).

## Recognise it

Reach for backtracking when:

* the question says **"return all ..."**: all subsets, all orderings, all combinations summing to
  a target, all valid sentences, all board placements;
* the question asks for **one solution that satisfies constraints**, and you can check partial
  solutions early (a word spelled on a grid, a sudoku, a placement with no conflicts);
* **n is small** (roughly n <= 10 to 20). Exponential output sizes are a strong hint that
  exhaustive search is expected.

If the question asks for a **count**, a **best value** or a **yes/no** instead of the solutions
themselves, and the same sub-question is asked again and again, memoise it: that is dynamic
programming (group 12). Combination Sum (alg64) enumerates; Coin Change (alg69) optimises over
the same choices.

## The template: choose, explore, un-choose

```python
def solve(items):
    out: list[list[int]] = []
    path: list[int] = []              # the partial solution, shared by the whole recursion

    def backtrack(state) -> None:
        if is_complete(path):         # a leaf (or, for subsets, every node)
            out.append(path.copy())   # COPY: `path` keeps changing after this line
            return
        for choice in candidates(state):
            if not is_valid(choice):  # prune: skip choices that cannot lead to a solution
                continue
            path.append(choice)       # 1. choose
            backtrack(next_state)     # 2. explore
            path.pop()                # 3. un-choose: restore exactly what step 1 changed

    backtrack(initial_state)
    return out
```

Draw the recursion tree before you type. For `subsets([1, 2, 3])` each level decides which
later element to add next, and every node is a subset:

```
[]
+-- [1] --- [1,2] --- [1,2,3]
|      \--- [1,3]
+-- [2] --- [2,3]
+-- [3]
```

## The shapes you will meet

| Shape | What the recursion carries | Next candidates | Exercise |
|---|---|---|---|
| Subsets / combinations | `start` index | `range(start, n)`, recurse with `i + 1` | alg62 |
| Combinations with reuse | `start`, remaining target | `range(start, n)`, recurse with `i` (same element again) | alg64 |
| Permutations | `used` flags | every `i` with `not used[i]` | alg63 |
| Cartesian product | position `k` | the options for position `k` | alg66 |
| Grid path search | cell `(r, c)`, index into the word | the 4 neighbours, not yet on the path | alg65 |

The `start` index is what prevents duplicates: a combination is always built in increasing index
order, so {1, 2} is never also built as {2, 1}.

**Duplicates in the input** (e.g. `[1, 2, 2]`): sort, then skip a candidate equal to the previous
one at the **same level**: `if i > start and nums[i] == nums[i - 1]: continue`.

**Grids**: mark the current cell (overwrite it with `'#'`, or add it to a `visited` set), explore the
neighbours, then **restore it on every exit path**, including the one that returns True.

## Pruning

Pruning is what turns a hopeless search into a fast one. Common forms:

* **Sort and break**: with sorted candidates, once one is too big for the remaining target, all
  later ones are too; `break` instead of `continue` (alg64).
* **Feasibility bounds**: not enough elements left to reach size k; remaining sum too small.
* **Cheap global checks first**: if the word needs three `'z'` and the board has two, return False
  before any DFS (alg65).
* **Most constrained choice first** (sudoku: fill the cell with the fewest options).

## Complexity: count the nodes, and compare with the output

The cost of backtracking is (number of nodes in the recursion tree) x (work per node). Because the
output itself is often exponential, the honest analysis is **output-sensitive**:

| Problem | Number of results | Cost to write each | Total |
|---|---|---|---|
| Subsets of n | 2^n | O(n) | O(n * 2^n) |
| Permutations of n | n! | O(n) | O(n * n!) |
| k-combinations of n | C(n, k) | O(k) | O(k * C(n, k)) |
| Phone letters, n digits | up to 4^n | O(n) | O(n * 4^n) |
| Word search, word length L | yes/no | - | O(R * C * 3^L) |

Say it like this: *"There are 2^n subsets, so any algorithm that lists them is at least O(n 2^n);
this one matches that bound."* Scale check for Python: 2^20 is about 10^6 (fine), 10! is 3.6 x 10^6
(fine), 12! is 4.8 x 10^8 (too slow).

The recursion depth is at most the length of one solution (n, or the word length), so recursion
limits are not an issue here, unlike in DP.

## Common bugs

1. `out.append(path)` instead of `out.append(path.copy())`: every entry is the same list, empty at
   the end.
2. Forgetting to un-choose, or un-choosing only some of the state (`path.pop()` but not
   `used[i] = False`).
3. Returning early (e.g. `return True` in word search) **before** restoring a modified cell.
4. Wrong index in the recursive call: `i + 1` (no reuse), `i` (reuse), `0` (reordered duplicates).
5. Mutating the caller's input (sorting it in place) without saying so.
6. Special case of the empty input: `letter_combinations("")` is `[]`, but `subsets([])` is `[[]]`.
   Read the statement.

## How to talk it through in an interview

1. "This asks for all X, so the output is exponential; I will backtrack."
2. Describe one level of the tree: *what is chosen at each level, and what the candidates are.*
3. Say what state the recursion carries (`path`, `start`, `used`, remaining target).
4. Say when a node is recorded (every node, or only complete leaves).
5. Mention the pruning.
6. Give the complexity in terms of the output size.
7. Trace the first few calls on the example before running anything.

Knowing `itertools.product`, `permutations`, `combinations` and `combinations_with_replacement` is
useful (the tests use them as references), but interviewers expect the recursion by hand.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg66 | Letter Combinations of a Phone Number | the bare template: fixed choices per level, no pruning |
| alg62 | Subsets | the `start` index; record every node; bitmask view |
| alg63 | Permutations | the `used` array; two pieces of state to undo |
| alg64 | Combination Sum | reuse (`i`, not `i + 1`); sort-and-break pruning |
| alg65 | Word Search | grid DFS; mark / restore cells; leave the input untouched |
