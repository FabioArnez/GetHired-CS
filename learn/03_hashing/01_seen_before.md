+++
id = "hash1"
title = "Have I seen this before?"
minutes = 40
tier = "core"
requires = ["cost1", "pyds3"]
leads_to = ["alg02", "alg01"]
summary = "Replace a loop that searches backwards with a set or dict that remembers what you have passed."
+++

**After this lesson you can** recognise a nested loop that only asks "is this value somewhere in the part I have
already walked past?", and replace it with one pass and a set or a dict.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this function and work out what it prints.

```python
def first_repeat(nums):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] == nums[j]:
                return nums[j]
    return None

print(first_repeat([4, 7, 1, 7, 4]))
```

The outer loop moves `j` to the right. For each `j`, the inner loop looks back at every position before it.
Position 3 is the first whose value (7) already appears earlier, so the function returns 7. The value 4 also
repeats, but only at position 4, and the function has returned by then.
:::

## The slow way, and why it is slow

That function is correct. Its cost is the problem. For every position it re-reads all the earlier positions, so
a list of n values with no repeat needs about n²/2 comparisons:

| n | comparisons when nothing repeats |
|---|---|
| 1 000 | about 500 000 |
| 100 000 | about 5 000 000 000 |

Look at what the inner loop is for. It asks one question, again and again: **have I seen this value before?**
It answers by re-reading, and re-reading costs up to n steps each time.

A set answers the same question in one step on average. It does not search: it computes from the value where
that value would be stored, and looks only there. So the plan is to keep a set of everything passed so far and
ask the set.

Run both versions. Then change `3000` to `6000` and run again: the slow one takes about four times as long, the
fast one about twice.

```python run
import time

def first_repeat_slow(nums):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] == nums[j]:
                return nums[j]
    return None

def first_repeat_fast(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return x
        seen.add(x)
    return None

nums = list(range(3000))  # nothing repeats: the worst case
for f in (first_repeat_slow, first_repeat_fast):
    start = time.perf_counter()
    f(nums)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.2f} ms")
```

## The pattern: one pass and a memory

Every solution of this kind has the same four parts. Learn the parts, not this particular program.

1. **Create the memory.** An empty set or dict for what you have passed.
2. **Walk the input once.** One loop, left to right.
3. **Ask the memory first.** Is the thing that would complete an answer with the current value already there?
4. **Then remember the current value.** Add it only after asking.

```python
def first_repeat(nums):
    seen = set()            # 1. create the memory
    for x in nums:          # 2. walk the input once
        if x in seen:       # 3. ask the memory first
            return x
        seen.add(x)         # 4. then remember the current value
    return None
```

Here is the loop on `[4, 7, 1, 7, 4]`, one row per round:

| `x` | is `x` in `seen`? | `seen` afterwards |
|---|---|---|
| 4 | no | {4} |
| 7 | no | {4, 7} |
| 1 | no | {4, 7, 1} |
| 7 | **yes**, return 7 | |

Now step through the same function on another list. Twice the view stops and asks you what the set will hold
after the next line.

::: trace
`seen` grows by one value per round, until the question on line 4 gets a yes.

```python
def first_repeat(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return x
        seen.add(x)  #? seen
    return None

print(first_repeat([6, 2, 6, 9]))
```

The list was read once, left to right, and never re-read. Each round asked the set one question, and the 9 was
never looked at.
:::

::: quiz
This version adds the current value to the set first, and only then asks whether it is there. What does
`first_repeat([4, 7, 1])` return?

```python
def first_repeat(nums):
    seen = set()
    for x in nums:
        seen.add(x)
        if x in seen:
            return x
    return None
```

- [ ] `None`, as before :: Trace the first round: 4 is added, and then the code asks whether 4 is in the set. It is.
- [x] `4` :: Yes. Every value finds itself, so the function returns the first element of any list. Asking before adding is what makes "seen" mean "seen earlier".
- [ ] `7` :: The loop never reaches 7. The first value already finds itself in the set.
- [ ] It raises an error :: Adding to a set and testing membership never raise for integers. The code runs and returns a wrong answer, which is harder to notice than a crash.
:::

::: predict
Trace this one on paper, one row per round: the value of `x`, then `seen` and `new` after that round.

```python
def count_new(nums):
    seen = set()
    new = 0
    for x in nums:
        if x not in seen:
            new += 1
        seen.add(x)
    return new, len(seen)

print(count_new([3, 3, 5, 3, 5, 9]))
```

Three values are new when they arrive: 3, 5 and 9. Adding a value that is already in a set changes nothing, so
the set also ends with three values.
:::

## What it costs

- **Time:** one pass, and each round does one membership test and one add, each O(1) on average. Total **O(n)**.
- **Space:** the set can grow to n values. **O(n)** extra memory.

You pay memory to save time. Say the trade aloud in an interview: "the nested loops are O(n²) time and O(1)
space; with a set it is O(n) time and O(n) space".

::: quiz
A colleague keeps the values seen so far in a list instead of a set. All the tests pass. What is the time
complexity of this function for a list of n values with no repeat?

```python
def first_repeat(nums):
    seen = []
    for x in nums:
        if x in seen:
            return x
        seen.append(x)
    return None
```

- [ ] O(n), there is still only one loop :: Count the work inside the loop, not the loops you can see. On a list, `x in seen` compares against the elements one by one.
- [x] O(n²), because `x in seen` scans the list :: Right. The inner loop is still there, hidden inside `in`. It gives the same answers and is just as slow as the first version.
- [ ] O(n log n) :: Nothing here sorts or halves. Membership in a list is a plain scan from the left.
- [ ] O(1) :: The loop alone visits all n values.
:::

## When "yes" is not enough, use a dict

A set can only say that a value was seen. Often you also need to know where it was, or how often. Then the
memory is a dict. Its **key** is what you will ask about later. Its **value** is what you will need when the
answer is yes.

A worked example. *Find two positions whose values differ by exactly `k`, where `k > 0`. Return them as
`[i, j]` with `i < j`, or `None` if there is no such pair.*

**Decide what completes an answer.** Standing at a value `x`, a partner seen earlier must be `x - k` or `x + k`.
Those are the two questions for the memory.

**Decide what to remember.** The answer needs positions, so remember value → position.

```python run
def pair_with_difference(nums, k):
    where = {}                              # 1. the memory: value -> position
    for j, x in enumerate(nums):            # 2. one pass
        for partner in (x - k, x + k):      # 3. ask first
            if partner in where:
                return [where[partner], j]
        where[x] = j                        # 4. then remember
    return None

print(pair_with_difference([10, 4, 13, 7, 1], 3))
```

The inner `for` runs exactly twice whatever the input size, so this is still one pass: O(n) time, O(n) space.

::: predict
What does this print? Keep the dict on paper as you go.

```python
def smallest_gap(nums):
    where = {}
    best = None
    for j, x in enumerate(nums):
        if x in where:
            gap = j - where[x]
            if best is None or gap < best:
                best = gap
        where[x] = j
    return best

print(smallest_gap([5, 1, 5, 2, 1, 1]))
```

`where[x] = j` overwrites the old position, so the dict always holds the most recent place each value was seen.
The gaps found are 2 (the two 5s), 3 (the 1s at positions 1 and 4) and 1 (the 1s at positions 4 and 5).
:::

::: note Coming from Java or C++
`set` and `dict` are Python's `HashSet` and `HashMap` (`unordered_set` and `unordered_map`). Three differences
catch people out. `d[key]` raises `KeyError` for a missing key; it neither returns null nor inserts a default, so
test with `key in d` or use `d.get(key)`. A dict keeps its keys in insertion order. Only immutable values can be
keys, so use a tuple where you would have used a list.
:::

## Your turn

::: arrange
Build a function that returns `True` when two equal values sit at most `k` positions apart. The four parts of
the pattern are all here.

```python
def has_close_repeat(nums, k):
    where = {}
    for j, x in enumerate(nums):
        if x in where and j - where[x] <= k:
            return True
        where[x] = j
    return False

print(has_close_repeat([1, 2, 3, 1], 3), has_close_repeat([1, 2, 3, 1], 2))
```
:::

::: exercise lhash01 complete
The loop is written for you. Fill in the two missing parts: the question for the memory, and the line that
remembers.
:::

::: exercise lhash02 write
Now the whole pattern on your own, with a dict. Decide first what completes an answer and what you must remember.
:::

::: explain
A one-pass search keeps a set `seen` of the values it has passed. Why must it test `x in seen` **before** it runs
`seen.add(x)`? Give an input where the other order goes wrong.
---
"Seen" has to mean "seen at an earlier position". If the current value is added first, it finds itself, so a
single value is reported as a repeat or paired with itself. For example `first_repeat([4, 7, 1])` would return 4,
and a pair search on `[3]` for two values adding up to 6 would pair position 0 with itself.
:::

## How to recognise it

Reach for this pattern when the slow solution has an inner loop that searches earlier elements for something
you can name in advance: the same value, a partner such as `target - x`, or a value seen at a certain distance.
The words "duplicate", "pair", "seen" and "first to repeat" in a problem statement are strong signals.

It does not apply when the inner loop needs an order rather than a membership answer, for example "the nearest
larger value to the left". That one needs a stack, which a later module covers.

Next, use it under the clock in the gym: alg02 is the plain seen-set, alg01 is the dict version.
