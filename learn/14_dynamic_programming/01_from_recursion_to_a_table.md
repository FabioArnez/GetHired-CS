+++
id = "dp1"
title = "From recursion to a table"
minutes = 45
tier = "core"
requires = ["rec2"]
leads_to = ["alg67", "alg68", "alg91", "py11"]
summary = "Turn a recursion that repeats its calls into a list that a loop fills from the small problems to the large one, and say what each cell means."
+++

**After this lesson you can** take a problem whose answer is built from the answers to smaller problems of the
same kind, write it as a recursion, give that recursion a memory, and then turn it round into a list that a
loop fills from the small problems to the large one.

## Start with a guess

Try this question before any explanation. A wrong guess is fine: working the numbers out by hand once is the
best preparation for the rest of the lesson.

::: predict
Stepping stones lead across a stream, and `heights[i]` is the height of stone `i`. You start on stone 0. A jump
goes 1 or 2 stones forward and costs the difference in height between the stone you leave and the stone you
land on. `cheapest(i)` returns the cheapest total cost of getting from stone 0 to stone `i`. Work out what this
program prints.

```python
heights = [4, 7, 2, 6, 8]

def cheapest(i):
    if i == 0:
        return 0
    if i == 1:
        return abs(heights[1] - heights[0])
    step = cheapest(i - 1) + abs(heights[i] - heights[i - 1])
    leap = cheapest(i - 2) + abs(heights[i] - heights[i - 2])
    return min(step, leap)

print(cheapest(4))
```

The cheapest way is 0 → 1 → 3 → 4, with jumps that cost 3, 1 and 2. If you answered 8, you took the cheaper
jump at every stone: first the leap down to the stone of height 2, which costs only 2, and from there 4 and 2
more. A first jump that looks expensive can pay off later, so no rule that looks at one stone finds the answer.
The safe way to get 6 on paper is to work out `cheapest(0)`, `cheapest(1)`, `cheapest(2)` and so on in that
order, each from the two before it: 0, 3, 2, 4, 6. If you did that, you have already done by hand what this
lesson ends with.
:::

## Step one: write the recursion, and say what it means

The function in the question was not found by luck. It comes from one sentence and one observation.

**The sentence** says what the function returns: "`cheapest(i)` is the cheapest total cost of getting from
stone 0 to stone `i`." Write such a sentence before any code. Everything else follows from it, and most
mistakes in this topic come from a sentence that was never written down.

**The observation** is about the last jump. Whatever way you take to stone `i`, its last jump is a step from
stone `i - 1` or a leap from stone `i - 2`. If it is a step, the best you can have paid before it is
`cheapest(i - 1)`, by the sentence. If it is a leap, it is `cheapest(i - 2)`. Add the cost of the last jump to
each and keep the smaller sum. The two calls ask the same question about a shorter crossing. Such a smaller
problem of the same kind is called a **subproblem**.

So the recursion is right. Its cost is the problem. The lesson on recursion that branches showed what two
calls on inputs that are only a little smaller lead to: a tree of calls in which the same calls come back
again and again. Step through it once more, on the five stones of the question.

::: trace calls=cheapest
Watch the drawing of the calls and look for `cheapest(2)`: it turns up twice, and both times everything below
it is worked out from nothing.

```python
heights = [4, 7, 2, 6, 8]

def cheapest(i):
    if i == 0:
        return 0
    if i == 1:
        return abs(heights[1] - heights[0])
    step = cheapest(i - 1) + abs(heights[i] - heights[i - 1])
    leap = cheapest(i - 2) + abs(heights[i] - heights[i - 2])
    return min(step, leap)  #? min(step, leap)

print(cheapest(4))
```

Nine calls for five stones, and you were asked for the value of `cheapest(2)` twice, as Python was. There are
only five different questions here, `cheapest(0)` to `cheapest(4)`.
:::

Every extra stone multiplies the number of calls by about 1.6, while the number of different questions grows
by one:

| stones | calls of the plain recursion | different questions |
|---|---|---|
| 5 | 9 | 5 |
| 21 | 21 891 | 21 |
| 41 | 331 160 281 | 41 |

A problem with these two properties is what **dynamic programming** is for: the answer is built from the
answers to subproblems, and the same few subproblems are needed again and again. The method is to solve every
subproblem once and keep its answer. (The name is historical: "programming" here means planning, not writing
code.)

## Step two: give it a memory

The first way to solve every subproblem once is the one from the lesson on recursion that branches: a dict
that holds every answer worked out so far. The function looks into the dict before it works anything out, and
stores what it works out. This is called **memoisation**.

::: trace calls=cheapest
The same five stones, with a memory. Watch what the second call of `cheapest(2)` does now.

```python
heights = [4, 7, 2, 6, 8]
memo = {}

def cheapest(i):
    if i == 0:
        return 0
    if i == 1:
        return abs(heights[1] - heights[0])
    if i in memo:
        return memo[i]
    step = cheapest(i - 1) + abs(heights[i] - heights[i - 1])
    leap = cheapest(i - 2) + abs(heights[i] - heights[i - 2])
    memo[i] = min(step, leap)  #? memo[i]
    return memo[i]

print(cheapest(4))
```

Seven calls where there were nine: the second `cheapest(2)` found its answer in `memo` and returned at once,
with no calls below it. On five stones that saves little. On 41 stones it is 79 calls in place of 331 million,
because every one of the 41 questions is worked out once.
:::

Python writes the memory for you. `functools.cache` is a **decorator**: a line that starts with `@`, stands
above a `def` and adds something to the function defined there. This one gives the function a dict of its
own, and **the key of that dict is the arguments of the call**.

```python
from functools import cache

heights = [4, 7, 2, 6, 8]

@cache
def cheapest(i):
    if i == 0:
        return 0
    if i == 1:
        return abs(heights[1] - heights[0])
    step = cheapest(i - 1) + abs(heights[i] - heights[i - 1])
    leap = cheapest(i - 2) + abs(heights[i] - heights[i - 2])
    return min(step, leap)
```

Because the arguments are the key, two things must hold. Every argument must be something a dict accepts as a
key: a number, a string or a tuple, and never a list. And the arguments must be all that the answer depends
on. Here that is `i` alone, because `heights` does not change between calls. So give a cached function
positions and amounts as arguments, and let it read the input from outside.

Working this way is called **top-down**: start from the question you want answered and let the recursion ask
for the smaller ones as it needs them. It has one weakness. Before the first answer comes back, the calls go
down a chain with one frame for every stone, and Python allows only about 1000 open calls. For a row of 5000
stones the cached function stops with a `RecursionError` before it has answered anything.

## Step three: turn it round and fill a list

Look at the order in which the memory was filled in the last trace: `memo[2]`, then `memo[3]`, then `memo[4]`.
The recursion started at the top, but the answers arrived from the bottom, the smallest first. So leave out
the way down. Make a list with one cell for every question and fill it with a loop, from the small questions
to the large one. When the loop comes to a cell, the cells it needs are filled already. This is called
**bottom-up**, and the list is the **table** of the dynamic programme.

Five questions turn a problem into a table. They are the same five in every lesson of this module:

1. **What does a cell mean?** One full sentence, the sentence of step one: `dp[i]` is the cheapest total cost
   of getting from stone 0 to stone `i`. (`dp` is the usual name for such a list.)
2. **Which earlier cells does it need?** The rule that fills a cell from other cells, read off the last
   decision. Such a rule is called a **recurrence**. Here: `dp[i]` is the smaller of `dp[i - 1]` plus the cost
   of a step and `dp[i - 2]` plus the cost of a leap.
3. **Where does it start?** The cells that need no other cell, the **base cases**: `dp[0] = 0`, and `dp[1]`,
   which has only one way in.
4. **In which order is it filled?** In an order that makes every cell ready when it is needed. Cell `i` needs
   two cells to its left, so from left to right.
5. **Where is the answer?** Here in the last cell, `dp[n - 1]`. In other problems it is somewhere else, so ask.

```python
def cheapest_crossing(heights):
    n = len(heights)
    dp = [0] * n                                  # 1. dp[i]: cheapest cost from stone 0 to stone i
    if n > 1:
        dp[1] = abs(heights[1] - heights[0])      # 3. it starts with dp[0] = 0 and dp[1]
    for i in range(2, n):                         # 4. the order: left to right
        step = abs(heights[i] - heights[i - 1])
        leap = abs(heights[i] - heights[i - 2])
        dp[i] = min(dp[i - 1] + step, dp[i - 2] + leap)    # 2. it needs the two cells before it
    return dp[n - 1]                              # 5. the answer: the last cell
```

Here is the table for six stones of heights `[4, 7, 2, 6, 8, 3]`, one row for each round of the loop:

| `i` | height | `dp[i - 1]` + step | `dp[i - 2]` + leap | `dp[i]` |
|---|---|---|---|---|
| 0 | 4 | | | 0, a base case |
| 1 | 7 | | | 3, a base case |
| 2 | 2 | 3 + 5 = 8 | 0 + 2 = 2 | **2** |
| 3 | 6 | 2 + 4 = 6 | 3 + 1 = 4 | **4** |
| 4 | 8 | 4 + 2 = 6 | 2 + 6 = 8 | **6** |
| 5 | 3 | 6 + 5 = 11 | 4 + 3 = 7 | **7** |

Now step through the loop on seven other stones. The drawing rings the cells that the next line reads and
marks the cell it writes. After the line has run, the cells the new value came from are underlined.

::: trace table=dp hide=n
Before each new cell is written, look at the two ringed cells and work out which of them wins.

```python
heights = [5, 1, 4, 9, 3, 7, 6]
n = len(heights)
dp = [0] * n
dp[1] = abs(heights[1] - heights[0])
for i in range(2, n):
    step = abs(heights[i] - heights[i - 1])
    leap = abs(heights[i] - heights[i - 2])
    dp[i] = min(dp[i - 1] + step, dp[i - 2] + leap)  #? dp[i]
print(dp[n - 1])
```

Every cell was written once and never changed again, and every cell it read had its final value. No call, no
frame, no memory to look into: one pass over a list.
:::

::: quiz
This program fills a list for stepping stones. A jump goes 1 or 2 stones forward and costs the difference in
height between the two stones. What does `dp[3]` hold when the loop has finished?

```python
heights = [6, 2, 5, 9, 4, 7]
dp = [0] * len(heights)
dp[1] = abs(heights[1] - heights[0])
for i in range(2, len(heights)):
    step = abs(heights[i] - heights[i - 1])
    leap = abs(heights[i] - heights[i - 2])
    dp[i] = min(dp[i - 1] + step, dp[i - 2] + leap)
```

- [ ] The cost of the cheapest single jump that lands on stone 3 :: That would be `min(step, leap)`. The line adds `dp[i - 1]` or `dp[i - 2]` to the jump, and those cells carry the cost of the whole way before it.
- [x] The cheapest total cost of getting from stone 0 to stone 3 :: Yes. Every cell answers the full question for a shorter crossing, and the cells to its right build on that.
- [ ] The cheapest total cost of getting from stone 3 to the last stone :: A table can be defined that way, but then cell `i` would read the cells to its right and the loop would run from the end. This loop reads cells to the left: crossings that start at stone 0.
- [ ] The cheapest cost of the whole crossing as far as it is known after three rounds :: A cell is not a draft of the final answer. Once written it is final, and it answers a question of its own: how cheaply can stone 3 be reached?
:::

## What it costs, and which cells you can drop

The cost of a table is quick to state: **the number of cells times the work for one cell**. Here that is n
cells and a fixed amount of work for each: **O(n) time**, where the plain recursion made about 1.6ⁿ calls. The
list takes **O(n) extra space**.

Often the space can go as well. Cell `i` reads only the two cells before it, so once `dp[i]` is written,
nothing will ever read `dp[i - 2]` again. Two variables that hold the last two cells, moved along after every
round, do the work of the whole list in **O(1) extra space**. You will put that version together at the end of
this lesson. The rule: a table needs only as many cells as its recurrence reaches back.

In an interview you would say: "n cells, constant work per cell, so O(n) time. Each cell reads only the last
two, so two variables are enough: O(1) space."

::: quiz
A table has n cells. Each cell is worked out from the `k` cells before it, at one step for each of them, and
the program keeps only the cells it will still read. What are its time and its extra space?

- [ ] O(n) time and O(1) space :: One loop over the cells is what you see, but every cell does `k` steps of work, and the next cell needs the last `k` cells, not the last two.
- [x] O(n · k) time and O(k) space :: Cells times work per cell is n times k, and the recurrence reaches back `k` cells, so `k` values have to be kept.
- [ ] O(n · k) time and O(1) space :: The time is right. Two variables were enough when a cell read the two cells before it. How far back does this recurrence reach?
- [ ] O(kⁿ) time and O(n) space :: That is the cost of the plain recursion, which works the same cells out again and again. In a table every cell is worked out once.
:::

## The other flavour: counting the ways

The stones asked for the *best* way, so the recurrence took the `min` of the possibilities. The other common
question is *how many* ways there are. Then the possibilities do not compete: each of them leads to ways of
its own, and the recurrence **adds** the cells.

A worked example. *A garden path of length `n` is laid from planks of length 1, 3 and 4, with as many of each
as you like. In how many different orders can planks be laid to give exactly that length? For n = 4 there are
four: 1+1+1+1, 1+3, 3+1 and 4.*

1. **What does a cell mean?** `ways[i]` is the number of different ways to lay a path of length `i`.
2. **Which earlier cells does it need?** Look at the last plank. It has length 1, 3 or 4, and before it lies a
   complete path of length `i - 1`, `i - 3` or `i - 4`. No way belongs to two of these groups, so `ways[i]`
   is `ways[i - 1] + ways[i - 3] + ways[i - 4]`, without the terms whose index would be below 0.
3. **Where does it start?** `ways[0] = 1`: there is exactly one way to lay a path of length 0, with no plank
   at all. With `ways[0] = 0` every cell would come out as 0, because every path grows from the empty one.
4. **In which order is it filled?** From left to right.
5. **Where is the answer?** In `ways[n]`. So the list has n + 1 cells, for the lengths 0 to n.

```python
def plank_orders(n):
    ways = [0] * (n + 1)              # 1. ways[i]: the number of ways to lay a path of length i
    ways[0] = 1                       # 3. it starts with the empty path
    for i in range(1, n + 1):         # 4. the order: left to right
        ways[i] = ways[i - 1]         # 2. the last plank has length 1 ...
        if i >= 3:
            ways[i] += ways[i - 3]    #    ... or 3 ...
        if i >= 4:
            ways[i] += ways[i - 4]    #    ... or 4
    return ways[n]                    # 5. the answer
```

| `i` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| `ways[i]` | 1 | 1 | 1 | 2 | 4 | 6 | 9 | 15 |

Two points about the cells at the edge. The tests `i >= 3` and `i >= 4` are needed even though nothing would
crash without them: a negative index is not an error in Python, `ways[-1]` is the last cell, so the line would
read a wrong cell and say nothing. And a length that cannot be laid at all gets the count 0, which adds
nothing. Under a `min` or a `max` such a cell needs a value that can never win: `float("inf")`, Python's
infinity, for a `min`, and `float("-inf")` for a `max`.

::: predict
Tiles of length 2 and 5 are laid in a row, and `ways[i]` counts the different rows of total length `i`. Rows
with the same tiles in another order count as different. What does this program print?

```python
ways = [0] * 8
ways[0] = 1
for i in range(1, 8):
    if i >= 2:
        ways[i] += ways[i - 2]
    if i >= 5:
        ways[i] += ways[i - 5]
print(ways)
```

The last tile has length 2 or 5, so a cell adds the cells 2 and 5 places to its left. Lengths 1 and 3 cannot be
laid and stay 0. Length 7 is the first with two rows: 2+5 and 5+2. If your list starts with 0, look at the
second line: the empty row counts as one way, and every other count grows from it.
:::

Whatever the flavour, the recurrence is found in the same way: **look at the last decision**. The last jump,
the last plank, the last item, taken or not. List its possibilities, say which smaller problem each of them
leaves, and combine: with `min` or `max` when they compete, with `+` when you count.

::: quiz
A row of prizes is worth `prizes[0]`, `prizes[1]` and so on, all positive amounts. You may take any of them,
but whenever you take a prize you must pass over the next two. `best[i]` is to hold the largest total that can
be won from the prizes at positions 0 to `i`. Which line fills cell `i` correctly, for `i` of 3 or more?

- [ ] `best[i] = best[i - 1] + best[i - 3]` :: Adding cells is the step for counting ways. Here "prize `i` is left" and "prize `i` is taken" compete, so you want the better one, and the value of prize `i` has to come in somewhere.
- [ ] `best[i] = max(best[i - 1], best[i - 1] + prizes[i])` :: The second case puts prize `i` on top of `best[i - 1]`, but that total may contain prize `i - 1` or `i - 2`, and then prize `i` is not allowed. Which is the last cell that is safe to build on?
- [x] `best[i] = max(best[i - 1], best[i - 3] + prizes[i])` :: The last decision is about prize `i`. Left: the best of positions 0 to `i - 1`. Taken: its value, and then nothing at `i - 1` and `i - 2`, so the best of positions 0 to `i - 3`.
- [ ] `best[i] = best[i - 3] + prizes[i]` :: This always takes prize `i`. The best total of positions 0 to `i` may leave it on the table, for example when prize `i - 1` is worth far more.
:::

::: note Names you will hear
The recursion with a memory is **memoisation** or **top-down** dynamic programming, and filling a table with a
loop is **tabulation** or **bottom-up**. What the index of a cell stands for is called the **state**, and the
recurrence is also called the **transition**. The two properties that make it all work have names too:
**optimal substructure** (the best answer is built from best answers to subproblems) and **overlapping
subproblems** (the same subproblems come up again and again).
:::

## Your turn

::: arrange
Build the stepping stones without a list: `before` holds what `dp[i - 2]` held and `last` what `dp[i - 1]`
held, and both move along after every round. The list of heights has at least two stones.

```python
def cheapest_crossing(heights):
    before, last = 0, abs(heights[1] - heights[0])
    for i in range(2, len(heights)):
        step = last + abs(heights[i] - heights[i - 1])
        leap = before + abs(heights[i] - heights[i - 2])
        before, last = last, min(step, leap)
    return last

print(cheapest_crossing([4, 7, 2, 6, 8, 3]))
```
:::

::: exercise ldp01 complete
The stones again, with jumps of up to `k` stones. The list and its loop are given. Fill in the recurrence,
which now looks back at up to `k` cells, and the place of the answer.
:::

::: exercise ldp02 write
Now all five questions on your own. This table asks for the best total, and one of its cells cannot be reached
at all: decide what that cell holds.
:::

::: explain
A recursion with a memory (top-down) and a loop that fills a list (bottom-up) work out the same cells, each
once. Name one thing the loop gives you that the recursion does not, and one thing that is easier with the
recursion.
---
The loop opens no calls, so it has no limit on depth: a list of 100 000 cells is filled without trouble, where
a recursion that deep stops with a `RecursionError`. The loop also lets you drop cells that will not be read
again, down to two variables when a cell needs only the two before it. The recursion is easier to write
straight from the recurrence: you do not have to work out an order in which the cells are ready, because every
call asks for what it needs, and it works out only the cells that the answer depends on.
:::

## How to recognise it

Reach for a table when a problem asks for the best, the cheapest, the longest or the number of ways, and the
answer for the whole input can be put together from the answers for a shorter input: a row of things handled
from left to right, where the last decision leaves the same problem on what comes before it. The test is the
tree of calls: if the same arguments come back again and again, a table with one cell for each different set
of arguments does the work once.

It does not apply when the smaller problems never repeat. A recursion on two halves asks every question once,
so there is nothing to remember. And when a problem wants every solution listed, not counted, there is no
short cut either: each one has to be built, which is the work of backtracking.

Before you code, say the five answers aloud: what a cell means, which cells it needs, where it starts, in
which order it is filled, where the answer is.

Next, in the gym: alg67 (Climbing Stairs) is the smallest table there is, and it counts. alg68 (House Robber)
takes or leaves each item of a row. alg91 (Decode Ways) counts again, with base cases that need care. py11
(Memoisation with functools.cache) practises the top-down form.
