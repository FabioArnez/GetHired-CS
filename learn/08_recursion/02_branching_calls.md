+++
id = "rec2"
title = "Recursion that branches: the tree of calls and its cost"
minutes = 45
tier = "core"
requires = ["rec1", "cost1"]
leads_to = ["py11"]
summary = "Draw the tree of calls of a function that calls itself more than once, count its calls, and tell when it repeats work."
+++

**After this lesson you can** draw the tree of calls of a function that calls itself more than once, count its
calls from the drawing, and tell when it works out the same thing again and again.

## Start with a guess

Before any explanation, try this question. A wrong guess is fine: it shows how you expect two calls to add up.

::: predict
`twice` calls itself two times. Work out the two numbers this program prints.

```python
def twice(n):
    if n == 0:
        return 1
    return twice(n - 1) + twice(n - 1)

print(twice(3), twice(10))
```

Each call returns the sum of two equal answers, so the value doubles every time `n` grows by 1: 1, 2, 4, 8 for
`n` from 0 to 3, and 1024 for `n` = 10. The function adds up nothing but the 1s of its base case, so the value
is also the number of times the base case is reached. The usual wrong answers are 6 and 20, because two calls
for each `n` sounds like 2 × n. But each of the two calls makes two calls of its own: the work is multiplied,
not added.
:::

## Two calls make a tree

A reminder from the last lesson: a recursive function has a **base case**, makes a **smaller call** and adds
**one step**, and every call has a frame of its own on the call stack. With one smaller call the calls form a
chain. This lesson is about functions that make two or more.

A worked example. *Return the largest of the values `nums[lo]` to `nums[hi]`, both included.* The last lesson
solved this with a chain: the first value against the best of the rest. There is another way to make the input
smaller: cut the range into two halves, ask for the largest value of each half, and keep the larger of the two
answers.

```python
def largest(nums, lo, hi):
    if lo == hi:                            # base case: a range of one value
        return nums[lo]
    mid = (lo + hi) // 2
    left = largest(nums, lo, mid)           # smaller call 1: the left half
    right = largest(nums, mid + 1, hi)      # smaller call 2: the right half
    return max(left, right)                 # one step: the larger of the two answers
```

Every call that is not a base case makes two calls. Write each call under the call that made it, and you get
the **tree of calls**. Here it is for `largest(nums, 0, 3)`, a list of four values. The list is the same in
every call, so the drawing shows only `lo` and `hi`. The numbers in brackets give the order in which the calls
start.

```text
                          [1] largest(0, 3)
                         /                 \
            [2] largest(0, 1)             [5] largest(2, 3)
             /            \                /            \
  [3] largest(0, 0)  [4] largest(1, 1)  [6] largest(2, 2)  [7] largest(3, 3)
```

Four words for this drawing are used in the rest of the course. The call at the top is the **root**. The calls
that a call makes are its **children**. A call that makes none, a base case, is a **leaf**. A **level** is one
row of the drawing.

Follow the numbers. Python runs one line at a time, so call [1] cannot make its second call before its first
call has *returned*, and call [2] returns only after [3] and [4] have returned. The whole left part of the tree
is finished before the right part starts. This order is called **depth-first**: go down as far as possible,
and come back up one level only when everything below is done.

Now look at the call stack. While call [4] runs, the stack holds [4], [2] and [1]. Call [3] has returned and
its frame is gone, and the calls [5], [6] and [7] do not exist yet. So the stack never holds the whole tree. It
holds **one path** from the root down to the call that is running, and it is never deeper than the tree has
levels.

Read every branching recursion in these four steps:

1. **Draw the tree.** The first call is the root. Under each call write the calls it makes, from left to right
   in the order of the code. A base case gets no children.
2. **Walk it depth-first.** That is the order in which everything happens: the first child of a call, with all
   that is under it, finishes before the second child starts.
3. **Count by level.** How many calls are on each level, and how many levels are there? The sum over the levels
   is the number of calls. The number of levels is the largest depth of the stack.
4. **Look for repeats.** Do two calls in the tree have the same arguments? Then the same work is done twice.

Step through `largest` on five values. In this program the list is a variable of the main program, and the
function reads it from there. That keeps the drawing of the calls small: each call shows only `lo` and `hi`.

::: trace calls=largest
Watch the drawing of the calls. It grows downwards on the left first, and a new branch appears only when a call
has returned. The frames show which calls are waiting.

```python
nums = [3, 5, 8, 9, 1]

def largest(lo, hi):
    if lo == hi:
        return nums[lo]
    mid = (lo + hi) // 2
    left = largest(lo, mid)
    right = largest(mid + 1, hi)
    return max(left, right)  #? max(left, right)

print(largest(0, 4))
```

Nine calls for five values, and never more than four frames of `largest` open at once. The call for the right
half, `largest(3, 4)`, started only after `largest(0, 2)` had returned 8, with every call below it finished.
:::

Now walk a recursion yourself. The next block shows no code: you make the moves.

::: hand show=nums,order
A function is given a stretch of this list, at first the whole list. It writes down the value in the middle
cell of its stretch. Then it calls itself on the cells of the stretch to the left of the middle and, when that
call has returned, on the cells to the right of the middle. A stretch without cells does nothing. Click the
cells in the order in which their values are written down; `order` collects them. Every stretch that comes up
has an odd number of cells, so its middle is a single cell. Press Done when the function has finished and
nothing is left to write down.

```python
nums = [14, 22, 35, 41, 58, 63, 77]
order = []

def visit(lo, hi):
    if lo > hi:
        return
    mid = (lo + hi) // 2
    order.append(nums[mid])  #! pick nums[mid]
    visit(lo, mid - 1)
    visit(mid + 1, hi)

visit(0, len(nums) - 1)
```

The middle of the whole list came first, then the whole left side: 22, and below it 14 and 35. Only then did
the right side start. Clicking 63 straight after 22 would take the calls level by level, but a recursion goes
depth-first: the call for the left side returns before the call for the right side is made.
:::

## Count the calls by level

How much work is the recursion on halves? Count its tree level by level, for a list of n = 8 values:

| level | calls on it | values in the range of each call |
|---|---|---|
| 1 | 1 | 8 |
| 2 | 2 | 4 |
| 3 | 4 | 2 |
| 4 | 8 | 1: the base cases |

From one level to the next the number of calls doubles and the ranges halve. Halving 8 reaches 1 after 3
steps, so there are 3 + 1 = 4 levels, and 1 + 2 + 4 + 8 = 15 calls. In general the tree has n leaves, one for
each value, and n − 1 calls above them: **2n − 1 calls** on about **log₂ n + 1 levels**. The count 2n − 1 also
holds when n is not a power of 2, because every call that is not a leaf joins two parts into one, and joining
n parts into one takes n − 1 joins.

| n values | calls: 2n − 1 | levels: the deepest the stack gets |
|---|---|---|
| 8 | 15 | 4 |
| 1 000 | 1 999 | 11 |
| 1 000 000 | 1 999 999 | 21 |

Each call does a fixed amount of work besides its two calls, so the time is O(n), the same class as a loop.
What the halving buys is depth. The chain of the last lesson is n frames deep, and in Python it fails beyond
about 1000 values. The version on halves is about log₂ n frames deep: O(log n) extra space, and 21 frames for
a million values.

In an interview you would say: "two calls on halves, so 2n − 1 calls: O(n) time, and the stack is O(log n)
deep".

::: predict
`count_calls` does nothing but count: every call counts itself and adds the counts of the two calls it makes.
Work out the two numbers this program prints.

```python
def count_calls(lo, hi):
    if lo == hi:
        return 1
    mid = (lo + hi) // 2
    return 1 + count_calls(lo, mid) + count_calls(mid + 1, hi)

print(count_calls(0, 7), count_calls(0, 15))
```

A range of 8 positions gives levels of 1, 2, 4 and 8 calls: 15 in all. A range of 16 has one more level, of 16
calls: 31. Both are 2n − 1. Two slips are common: counting only the base cases, which gives 8 and 16, and
doubling 15 to 30. A range twice as long means two trees of 15 calls and one more call on top that joins them.
:::

::: quiz
`largest` finds the largest value of a list by halves. It is called on a list of 1 000 000 values, as
`largest(nums, 0, 999999)`. About how many frames of `largest` are open at the moment when the call stack is
deepest?

```python
def largest(nums, lo, hi):
    if lo == hi:
        return nums[lo]
    mid = (lo + hi) // 2
    left = largest(nums, lo, mid)
    right = largest(nums, mid + 1, hi)
    return max(left, right)
```

- [x] About 20: one for every level of the tree :: Right. The stack holds one path from the root to the running call, and a range of a million values is down to one value after about 20 halvings.
- [ ] About 1 000 000: one for every value :: That is the number of base cases, and they never exist together: each has returned before the next one starts. Count the calls on the way from the first call down to one base case.
- [ ] About 2 000 000: one for every call :: That is the number of calls in the whole run. A frame is closed when its call returns. Which calls are still open while one base case is running?
- [ ] 2: the call that is running and the call that made it :: The call that made it is waiting, and so is the call that made that one, all the way up to the first call. How many times can a range of a million values be halved?
:::

## The other shape: inputs that shrink slowly

Here is a function that also makes two calls, with a very different tree. A made-up sequence of numbers starts
with 1 and 1, and from then on every number is the one before it plus twice the one before that: 1, 1, 3, 5,
11, 21, 43 and so on. The rule already refers to itself, and the code copies it:

```python
def seq(n):                                 # the number at position n, counting from 0
    if n < 2:                               # base case: the first two numbers are 1
        return 1
    return seq(n - 1) + 2 * seq(n - 2)      # two smaller calls, joined in one step
```

This is the tree of calls of `seq(5)`:

```text
                                  seq(5)
                         /                    \
                   seq(4)                      seq(3)
                /         \                   /      \
           seq(3)          seq(2)        seq(2)      seq(1)
          /     \          /    \        /    \
     seq(2)   seq(1)   seq(1) seq(0)  seq(1) seq(0)
     /    \
 seq(1)  seq(0)
```

Fifteen calls for n = 5. Compare the two trees. On halves, the input is half as large on every new level, so
the tree runs out of input after about log₂ n levels. Here the input is only 1 or 2 smaller on every new
level, so the tree has n levels on its left side and still about n/2 on its right side, and the number of
calls can double on each of them.

| n | calls made by `seq(n)` |
|---|---|
| 5 | 15 |
| 10 | 177 |
| 20 | 21 891 |
| 30 | 2 692 537 |
| 40 | 331 160 281 |
| 50 | 40 730 022 147 |

Each time n grows by 1, the number of calls grows by a factor of about 1.6. Add 10 to n and it is more than a
hundred times as large. That is **exponential** growth. The exact rate is about 1.62ⁿ, and "exponential, at
most 2ⁿ calls" is the answer an interviewer expects. On a laptop `seq(30)` returns at once, `seq(40)` takes
several seconds and `seq(60)` would run for more than a day. Notice that the stack is not the problem: it is
never more than n frames deep. The number of calls is the problem.

**One rule covers both shapes.** The levels decide the count, and how fast the input shrinks decides the
levels. Two calls on **halves** give about log₂ n levels and about 2n calls. Two calls on inputs that are only
**a little smaller**, such as n − 1 and n − 2, give about n levels and up to 2ⁿ calls.

::: trace calls=seq
Look for calls that turn up a second time with the same `n`, and at what happens when they do.

```python
def seq(n):
    if n < 2:
        return 1
    a = seq(n - 1)
    b = seq(n - 2)
    return a + 2 * b  #? a + 2 * b

print(seq(4))
```

Nine calls. `seq(2)` was worked out twice, from nothing both times, and `seq(1)` was called three times. The
function keeps no memory of what it has returned before.
:::

## The same call, again and again

That was step 4, **look for repeats**. In the tree of `seq(5)` above, `seq(3)` appears twice, `seq(2)` three
times and `seq(1)` five times, and every appearance is worked out from nothing, with all the calls below it.
This is where the explosion comes from. There are only six different questions, `seq(0)` to `seq(5)`, and they are
asked 15 times. For `seq(40)` there are 41 different questions, asked 331 million times.

The tree on halves has no repeats. The two halves of a range do not overlap, so no range `(lo, hi)` appears
twice in the drawing. Each of its 2n − 1 calls is work that has to be done.

::: quiz
How many separate times is `seq(2)` worked out during the call `seq(5)`?

```python
def seq(n):
    if n < 2:
        return 1
    return seq(n - 1) + 2 * seq(n - 2)
```

- [ ] Once: Python keeps the answer of a call it has made before :: It does not. A call with the same argument runs the whole body again. Draw the tree of calls and count the places where `seq(2)` stands.
- [ ] Twice: once below `seq(4)` and once below `seq(3)` :: `seq(4)` gets to `seq(2)` in two ways: directly, as its n − 2, and through its own `seq(3)`. Draw the two levels below `seq(4)` and count again.
- [x] Three times :: Yes. `seq(5)` calls `seq(4)` and `seq(3)`. Below `seq(4)` there is a `seq(2)` directly and another one under its `seq(3)`; the third is under the `seq(3)` that `seq(5)` calls itself.
- [ ] Five times :: That is the number of times `seq(1)` is called. Count only the places where the argument is 2.
:::

**The fix is a memory.** Keep a dict from argument to answer. Before working an answer out, look whether it is
in the dict already, and after working it out, store it there. Every different question is then worked out
once: `seq(40)` needs 79 calls where it needed 331 million. Paying memory to avoid repeated work in this way is
called **memoisation**, and Python has it ready-made: the line `@functools.cache` above a `def` gives the
function such a dict. It helps only when the tree has repeats, so it would do nothing for the recursion on
halves. Building a whole method on this idea is dynamic programming, the subject of a later module.

Run this. Then change both 27s to 30: the plain version takes about four times as long, and the version with
a memory does not notice.

```python run
import time

def seq(n):
    if n < 2:
        return 1
    return seq(n - 1) + 2 * seq(n - 2)

known = {}                              # the answers worked out so far: n -> seq(n)

def seq_with_memory(n):
    if n < 2:
        return 1
    if n not in known:                  # work it out the first time only
        known[n] = seq_with_memory(n - 1) + 2 * seq_with_memory(n - 2)
    return known[n]

for f in (seq, seq_with_memory):
    start = time.perf_counter()
    value = f(27)
    print(f"{f.__name__}(27) = {value}: {(time.perf_counter() - start) * 1000:.2f} ms")
```

## Choose or skip: the shape of a search

Many problems ask about all the ways of making a series of decisions: which items to take, which way to turn
at every corner. A branching recursion fits them directly: **one level of the tree for each decision, and one
branch for each choice**. Each leaf is then one complete series of decisions.

::: predict
Every call of `flips` makes one decision, `H` or `T`, adds it to `chosen` and passes the result down. Work out
the four lines this program prints, in order.

```python
def flips(chosen, left):
    if left == 0:
        print(chosen)
        return
    flips(chosen + "H", left - 1)
    flips(chosen + "T", left - 1)

flips("", 2)
```

The tree has one level for each decision, and its four leaves are the four series of two decisions. The
depth-first order decides the order of the lines: everything that starts with `H` is finished before anything
that starts with `T` begins, so the lines are `HH`, `HT`, `TH`, `TT`. `chosen` shows the other half of the
idea: a call passes down what has been decided so far, and a leaf sees the complete series.
:::

A worked example with a rule that forbids some choices. *A rucksack carries at most `room` kilograms, and
`weights` lists the weights of the items on the table. In how many ways can you choose items for it without
overloading it? Taking nothing counts as one way.*

Decide item by item. Item `i` is either **skipped** or **taken**. After that decision, what is left is the
same problem for the items from `i + 1` on, with the room that remains: a smaller input of the same shape.

**The promise:** `count_packs(weights, i, room)` returns the number of ways to choose among the items from
position `i` on so that the chosen ones weigh at most `room` together.

```python
def count_packs(weights, i, room):
    if i == len(weights):                   # base case: every item is decided,
        return 1                            # which makes one finished choice
    ways = count_packs(weights, i + 1, room)                        # skip item i
    if weights[i] <= room:                                          # take item i, if it fits
        ways += count_packs(weights, i + 1, room - weights[i])
    return ways
```

Here is the tree of `count_packs([3, 4, 2], 0, 6)`. Every call is shown as its `(i, room)`. The left branch
below a call is "skip item `i`" and the right branch is "take item `i`", so the first row decides about the 3,
the second about the 4 and the third about the 2. The bottom row holds the base cases.

```text
                              (0, 6)
                        /               \
                  (1, 6)                 (1, 3)
                /        \              /       \
          (2, 6)          (2, 2)     (2, 3)      x      the 4 does not fit into a room of 3
          /    \          /    \     /    \
     (3, 6)  (3, 4)  (3, 2)  (3, 0) (3, 3)  (3, 1)
```

The answer is the number of leaves, 6: one leaf for each choice that fits. One branch is missing, at the `x`.
With the 3 in the rucksack the 4 no longer fits, so that call is never made, and neither is anything that
would have come below it. Cutting off a branch that cannot lead to an answer is called **pruning**.

What it costs: with n items and nothing pruned, the tree has n + 1 levels, and each level has twice as many
calls as the one above it. That makes 2ⁿ leaves and 2ⁿ⁺¹ − 1 calls: O(2ⁿ) time, with a stack that is only
n + 1 frames deep. For 20 items that is two million calls, which is fine. For 40 items it is two million
million. So a choose-or-skip recursion is a tool for small n, and the limit on n in a problem statement tells
you whether it is what the author had in mind.

Step 4 applies here as well. Two different choices with the same total weight arrive at the same
`(i, room)`, so with many items this tree has repeats. Remembering their answers is where dynamic programming
starts.

::: note Names you will hear
The shape on halves is called **divide and conquer**: split the input, solve the parts, join the answers.
Merge sort is its best-known use. Remembering answers in a dict is **memoisation**, the first step into
dynamic programming. A choose-or-skip search that builds one series of decisions, and takes the last decision
back before it tries the next choice, is called **backtracking**. All three are branching recursions, and you
read all three with the same four steps.
:::

## Your turn

::: arrange
Build a function that adds up the values `nums[lo]` to `nums[hi]` by halves: a base case for a range of one
value, and two calls joined by one addition.

```python
def total(nums, lo, hi):
    if lo == hi:
        return nums[lo]
    mid = (lo + hi) // 2
    return total(nums, lo, mid) + total(nums, mid + 1, hi)

print(total([4, 1, 7, 2, 6], 0, 4))
```
:::

::: exercise lrec03 complete
A recursion on halves in which joining the two answers takes some thought. The base case and the middle are
written for you. Fill in the two calls and the step that joins their answers.
:::

::: exercise lrec04 write
Now a search on your own: one level for each decision, one branch for each choice. Decide first what your
function promises and what a call has to pass down.
:::

::: explain
A function `seq(n)` returns `seq(n - 1) + 2 * seq(n - 2)`, and 1 when n is below 2. A function
`largest(nums, lo, hi)` returns the larger of `largest(nums, lo, mid)` and `largest(nums, mid + 1, hi)`, where
`mid` is the middle of the range. Both make two calls. A dict that remembers the answer for every argument
turns `seq(40)` from hundreds of millions of calls into fewer than a hundred. Why would the same dict not make
`largest` any faster?
---
A memory helps only when the same question is asked more than once. In the tree of `seq`, different branches
arrive at the same n: `seq(3)` is called by `seq(5)` and again by `seq(4)`, so most calls repeat earlier ones.
In the tree of `largest`, the two halves of a range do not overlap, so every call has a different range and no
answer would ever be looked up a second time. `largest` is fast already: halving gives only about 2n calls.
:::

## How to recognise it

Reach for a branching recursion in two situations:

- **The input splits into parts that can be solved on their own**, most often two halves, and the answers are
  cheap to join. Signals: the words "split" and "merge", or a job that is easy once both halves are done.
- **The answer depends on a series of decisions**, and you have to count or try all the ways. Signals: "in how
  many ways", "every way to choose", "all the possible", together with a small limit on n, about 20 or less.

Before you write one, draw the top three levels of its tree and say the count aloud: "two branches on each of
n levels, so up to 2ⁿ calls, and the stack is n deep".

Be suspicious when both calls get inputs that are only a little smaller: check the tree for repeats. If the
same arguments come back, plain recursion is exponential and a memory repairs it. And do not branch at all
when one pass over the input answers the question: the largest value of a list needs no tree, only a loop.

Next come trees. There the data itself has the shape of the drawings in this lesson, and one call for each
node, asking both sides and joining the answers, is the natural way to walk it.
