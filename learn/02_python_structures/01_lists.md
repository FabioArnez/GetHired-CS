+++
id = "pyds1"
title = "Lists: a row of numbered slots"
minutes = 40
tier = "core"
requires = ["cost1"]
leads_to = ["py04", "py09"]
summary = "Say what each list operation costs by picturing what has to move, and build results at the cheap end."
+++

**After this lesson you can** say what each common list operation costs by picturing what has to move, and write
loops that build their result at the cheap end of the list.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
Both functions build a list of n numbers. For n = 100 000, how do their running times compare?

```python
def build_at_end(n):
    result = []
    for x in range(n):
        result.append(x)
    return result

def build_at_front(n):
    result = []
    for x in range(n):
        result.insert(0, x)
    return result
```

- [ ] About the same: each loop calls one list method n times :: Count what one call has to do, not how many calls there are. Where do the values already in the list go when a new one arrives at position 0?
- [ ] `build_at_front` takes about twice as long :: Twice would mean that each `insert(0, x)` costs two steps. Its cost depends on how many values are already in the list.
- [x] `build_at_front` is hundreds of times slower :: Yes. Each `insert(0, x)` first moves every value already in the list one slot to the right, so the whole loop makes about n²/2 moves. `append` moves nothing.
- [ ] `build_at_front` is faster, because slot 0 is the first one Python reaches :: Reaching a slot takes one step for every position. The cost is in making room there.
:::

## A list is a row of slots

A Python list is one block of memory, divided into slots of equal size that sit side by side and are numbered
from 0. A slot does not contain the value itself. It holds a **reference**: the place in memory where the value
lives, drawn as an arrow below. Computer scientists call this structure a **dynamic array**.

```text
nums holds 7, 3 and 9

index:      0     1     2    (spare)
         +-----+-----+-----+-----+
nums --> |  .  |  .  |  .  |     |
         +--|--+--|--+--|--+-----+
            v     v     v
            7     3     9
```

A list that has grown usually has a few unused slots at the end, like the spare one here. They matter in the
next section.

Because the slots have the same size and sit side by side, Python can compute where slot `i` is: the start of
the row plus `i` slot sizes. That is one small calculation, whether the list has ten values or ten million. So:

- `nums[i]` and `nums[i] = x` are **O(1)**: a fixed amount of work, whatever the length.
- `nums[-1]` is the last value and `nums[-2]` the one before it. A negative index counts from the end; Python
  turns `-1` into `len(nums) - 1`. Also O(1).
- `len(nums)` is O(1): the list stores its length and does not count.

## The end is cheap, the front is expensive

Adding and removing are different, because the values must stay side by side with no gaps. Start each time
from the row above (from here on, the pictures write a value inside its slot):

```text
start                | 7 | 3 | 9 |   |

nums.append(5)       | 7 | 3 | 9 | 5 |     the spare slot is filled: nothing moves

nums.insert(0, 5)    | 5 | 7 | 3 | 9 |     slot 0 must be free first, so 9, 3 and 7
                                           each move one slot to the right: 3 moves

nums.pop()           | 7 | 3 |   |   |     the last slot is emptied: nothing moves

nums.pop(0)          | 3 | 9 |   |   |     slot 0 is emptied, then 3 and 9 each move
                                           one slot to the left to close the gap
```

With n values in the list, `insert(0, x)` and `pop(0)` move about n values: **O(n)**. `append(x)` and `pop()`
move none: **O(1)**.

What if there is no spare slot? Then `append` first moves the whole row to a larger block with new spare slots,
which costs O(n); because each new block is larger in proportion to the list, this happens rarely, and the cost
per `append`, averaged over many appends, stays constant, which is called **amortised O(1)**.

The same picture gives the cost of everything else:

- `nums.insert(i, x)`, `nums.pop(i)` and `del nums[i]` move the values after position `i`. In the middle that
  is half the list: O(n). Only at the end is it O(1).
- `x in nums` has no way to compute where `x` might be. It compares `x` with slot 0, then slot 1, and so on,
  until it finds it or reaches the end: up to n comparisons, **O(n)**. `nums.index(x)` and `nums.count(x)` walk
  the list in the same way.
- `nums.remove(x)` does both: it searches for `x` from the left, then moves everything after it one slot to
  the left. O(n).

Run this. Then change `40_000` to `80_000` and run it again: the two `front` functions take about four times as
long (twice as many calls, each moving twice as many values), the two `end` functions about twice.

```python run
import time

def build_at_end(n):
    result = []
    for x in range(n):
        result.append(x)

def build_at_front(n):
    result = []
    for x in range(n):
        result.insert(0, x)

def empty_from_end(n):
    nums = list(range(n))
    while nums:
        nums.pop()

def empty_from_front(n):
    nums = list(range(n))
    while nums:
        nums.pop(0)

n = 40_000
for f in (build_at_end, build_at_front, empty_from_end, empty_from_front):
    start = time.perf_counter()
    f(n)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms")
```

::: quiz
`nums` is a list of one million numbers. Which of these lines does the same small amount of work however long
the list is?

- [ ] `nums.insert(500_000, 5)` :: Slot 500 000 is found in one step, but it is occupied. Think about what has to happen to the values from there to the end before 5 can go in.
- [ ] `5 in nums` :: A list cannot compute where a value is. It compares 5 with one slot after another until it finds it or reaches the end.
- [ ] `nums.remove(5)` :: It first has to find 5, comparing from the left, and then it has to close the gap that 5 leaves.
- [x] `nums[500_000] = 5` :: Right. The place of a slot is computed from its index, in the middle of the list as anywhere else, and overwriting a slot moves nothing: O(1). The other three walk the list or move its values: O(n).
:::

## A slice is a copy

`nums[a:b]` builds a **new list** with the values from position `a` up to, but not including, position `b`.
Building it means copying one reference per value, so a slice of k values costs **O(k)**.

| slice | what you get |
|---|---|
| `nums[:3]` | the first three values |
| `nums[3:]` | everything except the first three |
| `nums[-3:]` | the last three values |
| `nums[1:-1]` | everything except the first and the last |
| `nums[:]` | a copy of the whole list |
| `nums[::-1]` | a reversed copy |

A slice never raises for positions that do not exist; it gives what is there. With `nums = [7, 3, 9]`,
`nums[1:99]` is `[3, 9]`.

A plain assignment is different. `b = a` copies nothing: it gives the same row of slots a second name.

::: predict
Three names, but how many lists? Work out what this prints.

```python
a = [1, 2, 3]
b = a
c = a[:]
a.append(4)
b[0] = 9
print(a, b, c)
```

`b = a` makes `b` a second name for the one list, so the `append` through `a` and the assignment through `b`
both change that list, and both names show `[9, 2, 3, 4]`. `c = a[:]` copied the three values into a new row
before any change, so `c` is still `[1, 2, 3]`.
:::

Because a slice looks so small on the page, its cost is easy to overlook inside a loop.

::: quiz
`handle(x)` does a fixed amount of work. What is the total cost of this function for a list of n values?

```python
def handle_all(nums):
    while nums:
        handle(nums[0])
        nums = nums[1:]
```

- [ ] O(n): one loop, and each round deals with one value :: Count the work inside one round. `nums[1:]` does not move the start of the existing row forward, as a slice does in some other languages. Think about what it builds.
- [x] O(n²): every round copies the rest of the list :: Right. `nums[1:]` builds a new list of all the remaining values: n - 1 copies, then n - 2, and so on, about n²/2 in total. A plain `for x in nums:` does the same job in O(n).
- [ ] O(n log n): the list gets shorter every round :: Halving the list each round would give about log n rounds. Here it loses one value per round, so there are n rounds, and each one copies what is left.
:::

## The cost table

`n` is the length of `nums`, `m` the length of `other`.

| operation | cost | why |
|---|---|---|
| `nums[i]`, `nums[i] = x`, `nums[-1]` | O(1) | the place of the slot is computed |
| `len(nums)` | O(1) | the length is stored |
| `nums.append(x)` | O(1) amortised | fills a spare slot at the end |
| `nums.pop()` | O(1) | empties the last slot |
| `nums.insert(0, x)`, `nums.pop(0)` | O(n) | every value moves one slot |
| `nums.insert(i, x)`, `nums.pop(i)`, `del nums[i]` | O(n) | the values after position `i` move |
| `x in nums`, `nums.index(x)`, `nums.count(x)` | O(n) | compares slot after slot |
| `nums.remove(x)` | O(n) | searches, then closes the gap |
| `min(nums)`, `max(nums)`, `sum(nums)` | O(n) | reads every slot |
| `nums[a:b]` | O(b - a) | copies that many references |
| `nums + other` | O(n + m) | builds a new list from both |
| `nums.extend(other)` | O(m) | appends the values of `other` at the end |
| `[0] * n` | O(n) | fills n slots |
| `nums.reverse()` | O(n) | swaps the values of the list itself |

## Idioms that interviews reward

These five replace most index arithmetic.

```python
names = ["ana", "bo", "cy"]
scores = [7, 9, 8]

for i, name in enumerate(names):         # position and value together: 0 ana, 1 bo, 2 cy
    print(i, name)

for name, score in zip(names, scores):   # two lists side by side: ana 7, bo 9, cy 8
    print(name, score)

for name in reversed(names):             # from the last to the first, without making a copy
    print(name)

squares = [s * s for s in scores]        # a comprehension builds a new list: [49, 81, 64]
high = [s for s in scores if s >= 8]     # ... and can keep only some values: [9, 8]
last, before_last = scores[-1], scores[-2]   # negative indices: 8 and 9
```

- `enumerate(names)` replaces `for i in range(len(names))` followed by `names[i]`. It adds O(1) per round.
- `zip(a, b)` also adds O(1) per round, and stops at the end of the shorter list. `zip(nums, nums[1:])` pairs
  every value with its right-hand neighbour; the slice is one O(n) copy.
- A comprehension, `[expression for x in items if condition]`, appends for you, so it costs O(n).
- `reversed(nums)` reads the slots from the end. `nums[::-1]` builds a reversed copy. `nums.reverse()` reverses
  the list itself and returns `None`.

::: predict
What does this print? Go through it line by line.

```python
names = ["ana", "bo", "cy", "di"]
scores = [7, 9, 8, 9]
high = [name for name, score in zip(names, scores) if score >= 8]
for i, name in enumerate(reversed(high)):
    print(i, name)
print(scores[-2:])
```

`zip` pairs each name with its score, and the comprehension keeps the names whose score is at least 8:
`['bo', 'cy', 'di']`. `reversed` reads that list from the end, and `enumerate` numbers what it is given from 0,
so `di` gets 0. The numbers are positions in the reversed order, not in `high`. `scores[-2:]` is the last two
values.
:::

### Collect at the end, reverse once

Some results arrive back to front. Take the digits of a number in base 2: `n % 2` is the *last* digit, and
`n // 2` is the number that remains. The digits come out last one first, so it is tempting to put each new
digit at the front with `digits.insert(0, d)`. That is O(k) per digit and O(k²) for k digits. The idiom has two
steps:

1. **Collect at the end.** `append` each value in the order in which it arrives: O(1) each.
2. **Reverse once.** One `reverse()` after the loop: O(k).

```python run
def to_base(n, base):
    digits = []
    while n > 0:
        digits.append(n % base)    # 1. collect at the end
        n //= base
    digits.reverse()               # 2. reverse once
    return digits

print(to_base(11, 2))
```

`to_base(11, 2)`, one row per round:

| `n` before | `n % 2` | `digits` after the append | `n` after |
|---|---|---|---|
| 11 | 1 | [1] | 5 |
| 5 | 1 | [1, 1] | 2 |
| 2 | 0 | [1, 1, 0] | 1 |
| 1 | 1 | [1, 1, 0, 1] | 0 |

Then `reverse()` turns `[1, 1, 0, 1]` into `[1, 0, 1, 1]`, and 11 is indeed 8 + 2 + 1. Try `to_base(4096, 10)`.

Now step through the same function in base 10, where every digit is easy to check. The view stops before each
of the first three appends, and once more before the `reverse()`.

::: trace
The digits of 5038 arrive last one first. Watch where each one lands in `digits`, and what the single
`reverse()` does after the loop.

```python
def to_base(n, base):
    digits = []
    while n > 0:
        digits.append(n % base)  #? digits
        n //= base
    digits.reverse()  #? digits
    return digits

print(to_base(5038, 10))
```

Four appends, each at the end of the list, where nothing has to move. Then one `reverse()` put the digits in
reading order. No value was inserted at the front at any point.
:::

One more trap of the same kind: `result = result + [x]` builds a whole new list every round, O(n) each time.
`result.append(x)` adds to the list that is already there.

## The pitfall: changing a list while you loop over it

::: predict
This loop is meant to remove every 2 from the list. What does it print?

```python
nums = [1, 2, 2, 3]
for x in nums:
    if x == 2:
        nums.remove(x)
print(nums)
```

A `for` loop over a list keeps a hidden position: 0, 1, 2, and so on. At position 1 it finds a 2 and removes
it. Everything after it moves one slot to the left, so the list is now `[1, 2, 3]`, with the second 2 in slot 1.
The loop goes on to position 2, where 3 now sits. The second 2 moved into a slot that the loop had already
passed, so it is never looked at.
:::

Now step through a loop of the same kind and watch the hidden position. In this program `enumerate` hands that
position out as `i`, and the view draws it under the list. The loop is meant to remove every value above 5.

::: trace mark=nums[i]
At the start of every round the loop moves `i` one slot to the right, whatever happened to the list in the
round before. Before each of the first three rounds the view asks which value the loop will take.

```python
nums = [4, 6, 8, 5, 7]
for i, x in enumerate(nums):  #? x
    if x > 5:
        nums.remove(x)
print(nums)
```

When 6 was removed, 8 moved one slot to the left, into slot 1, which the loop had already passed. The loop went
on to slot 2 and found 5 there. So 8 was never looked at, and it is still in the list.
:::

The rule: do not remove from, or insert into, the list you are looping over. **Read the old list and build a
new one** with the values you want to keep:

```python
nums = [1, 2, 2, 3]
kept = [x for x in nums if x != 2]    # [1, 3]
```

This is also faster. Every `remove` is O(n), so removing many values one by one is O(n²). The comprehension is
one pass: O(n).

::: note Coming from Java or C++
A Python list is an `ArrayList` or a `std::vector`, not a linked list. It has no fixed element type: every slot
holds a reference, as in an `ArrayList<Object>`. `nums[-1]` is the last element, not an error. A slice such as
`nums[1:4]` is always a new list, never a view (NumPy arrays differ here). There is no
`for (i = 0; i < n; i++)`: loop over the values, and ask `enumerate` for the position when you need it.
:::

## Your turn

::: arrange
Build a function that returns the positions at which `target` appears in a list.

```python
def positions_of(nums, target):
    found = []
    for i, x in enumerate(nums):
        if x == target:
            found.append(i)
    return found

print(positions_of([5, 2, 5, 5, 1], 5))
```
:::

::: exercise lpy01 complete
The loop is written for you. Fill in what happens to each value, and the line that builds the answer. Nothing
needs to be removed from a list, or inserted at the front of one.
:::

::: exercise lpy02 write
Now on your own. The data arrives in the opposite order to the one you must return. Decide where each new
value goes in your result, and what that costs.
:::

::: explain
`nums.append(x)` and `nums.insert(0, x)` both add one value to a list. In your own words: why is the first O(1)
and the second O(n)? And what does that mean for a loop that builds a list of n values with one or the other?
---
A list is a row of slots that sit side by side without gaps. `append` fills a spare slot after the last value,
so nothing that is already in the list has to move. `insert(0, x)` needs slot 0, so every value in the list
must first move one slot to the right: n moves for a list of n values. A loop that appends n times costs O(n)
in total. A loop that inserts at the front n times makes 0 + 1 + 2 + ... moves, about n²/2, which is O(n²).
:::

## How to recognise it

A list is the right structure when you need values in an order, read them by position, and add or remove at
the end. In any loop, check each line against the cost table: `insert(0, ...)`, `pop(0)`, `remove`, `in`, a
slice or a `+` inside a loop each multiply the cost of the loop by n. When the answer comes out back to front,
collect at the end and reverse once.

A list is the wrong structure when you must take values from the front again and again; that is a queue, and
the lesson on stacks and queues gives you one with a cheap front. It is also the wrong structure when you keep
asking "is x in here?", which is the subject of the lesson on dicts and sets.

Next, use these idioms under the clock in the gym: py04 builds lists in one pass with `enumerate` and `zip`,
and py09 cuts a stream of items into batches, one list at a time.
