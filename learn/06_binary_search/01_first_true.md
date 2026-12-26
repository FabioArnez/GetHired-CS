+++
id = "bs1"
title = "Find the boundary: the first position where a test turns true"
minutes = 45
tier = "core"
requires = ["pyds6"]
leads_to = ["alg25", "alg26"]
summary = "Write one binary search, for the first position that passes a yes-or-no test, and get the other answers from it."
+++

**After this lesson you can** write, without an off-by-one error, a binary search that returns the first
position where a yes-or-no test is true, get the other sorted-list answers from it (where a value starts, where
it ends, how often it occurs, where it would be inserted), and state the invariant that makes the loop correct.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick. One warning: the list in it is not sorted. Decide for yourself whether that matters.

::: predict
The list is not sorted. Trace the loop on paper with one row per round (`lo`, `hi`, `mid`). What does it print?

```python
nums = [3, 9, 5, 1, 8, 2, 6]

lo, hi = 0, len(nums)
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] % 2 == 0:
        hi = mid
    else:
        lo = mid + 1
print(lo)
```

The loop never compares two values with each other. It asks every value it looks at the same yes-or-no question:
"are you even?". Along the list the answers are no, no, no, no, yes, yes, yes, so they switch once. Round 1:
`mid` is 3, the value 1 is odd, so `lo = 4`. Round 2: `mid` is 5, the value 2 is even, so `hi = 5`. Round 3:
`mid` is 4, the value 8 is even, so `hi = 4`. The loop ends with `lo == hi == 4`, the position of the first even
value. If you expected nonsense because the list is not sorted: binary search does not need sorted values. It
needs answers that switch once.
:::

## The slow way, and the risky way

The sorting lesson gave you one binary search: the first position whose value is greater than or equal to a
target. Real questions about a sorted list come in more forms than that. Take
`nums = [2, 4, 7, 7, 7, 9, 12, 15]`:

| question | answer |
|---|---|
| Where is the first 7? | position 2 |
| Where is the last 7? | position 4 |
| How many 7s are there? | 3 |
| How many values are smaller than 7? | 2 |
| Which is the last position whose value is at most 8? | position 4 |

There are two obvious ways to answer them, and both have a price.

**The slow way** walks along the list from the left until the answer shows: up to n looks for a list of n
values, O(n).

**The risky way** writes a fresh halving loop for each question and adjusts it by feel: `<` here, `<=` there,
`mid - 1` in one branch. Each new loop is a new chance to be off by one, or to never end.

There is a third way. Ask every position a yes-or-no question and write the answers under the list:

```text
position         0    1    2    3    4    5    6    7
nums             2    4    7    7    7    9    12   15

nums[i] >= 7     no   no   yes  yes  yes  yes  yes  yes     first yes: position 2
nums[i] > 7      no   no   no   no   no   yes  yes  yes     first yes: position 5
```

Because the list is sorted, each row of answers is a run of "no" followed by a run of "yes". The place where a
row switches is its **boundary**: the first position that says yes. All five answers of the table come from the
two boundaries 2 and 5:

| question | from the boundaries |
|---|---|
| the first 7 | 2, the boundary of `>= 7` (once you have checked that the value there is a 7) |
| the last 7 | 5 - 1 = 4, one position before the boundary of `> 7` |
| how many 7s | 5 - 2 = 3, the distance between the two boundaries |
| how many values are smaller than 7 | 2, everything in front of the boundary of `>= 7` |
| the last position with a value of at most 8 | the boundary of `> 8` is 5 as well, so 5 - 1 = 4 |

So one loop is enough, if it can find the first yes of any test.

::: quiz
`nums` is sorted from small to large. You want the number of values that are **at most 10**, and you have a loop
that finds the first position where a test says yes (the answers must run no, ..., no, yes, ..., yes). Which
test makes the position it finds equal to that number?

- [ ] `nums[i] >= 10` :: The first position that says yes to this has only values smaller than 10 in front of it, so a 10 in the list is not counted. Try it on `[5, 10, 10, 12]`.
- [x] `nums[i] > 10` :: Right. In front of the first value greater than 10 stand exactly the values that are at most 10, and a position is also the number of items in front of it.
- [ ] `nums[i] <= 10` :: Write the answers under a sorted list: yes, yes, ..., no, no. They run the wrong way round, so the first yes is position 0 whenever the list starts with a small value.
- [ ] `nums[i] == 10` :: Its answers run no, yes, no: they switch twice, and they never say yes when the list holds no 10. The loop needs a single switch from no to yes.
:::

## One template: the first position that passes

Here is that loop. It has the steps of the loop in the sorting lesson, with one change: the test is no longer
written into it. You hand the test over as a function `ok`, and `ok(i)` answers yes (`True`) or no (`False`) for
position `i`.

1. **Name the test.** A yes-or-no question about one position, whose answers run no, ..., no, yes, ..., yes.
2. **Set the range.** `lo, hi = 0, n`. The answer is one of the numbers from `lo` to `hi`, both included, and
   `n` stands for "no position passes".
3. **Look at the middle.** `mid = (lo + hi) // 2`.
4. **Throw away a half.** If `mid` passes, it may be the first position that does, so keep it: `hi = mid`. If it
   fails, so does everything to its left: `lo = mid + 1`.
5. **Return `lo`.** The loop ends when `lo == hi`: one candidate is left.

```python
def first_true(n, ok):
    lo, hi = 0, n               # 2. set the range; n means "no position passes"
    while lo < hi:
        mid = (lo + hi) // 2    # 3. look at the middle
        if ok(mid):             # 1. the test
            hi = mid            # 4. mid passes: keep it, drop everything to its right
        else:
            lo = mid + 1        # 4. mid fails: drop it and everything to its left
    return lo                   # 5. the first position that passes, or n

nums = [2, 4, 7, 7, 7, 9, 12, 15]
first_seven = first_true(len(nums), lambda i: nums[i] >= 7)     # 2
after_sevens = first_true(len(nums), lambda i: nums[i] > 7)     # 5
```

A reminder: `lambda i: nums[i] >= 7` is a small function without a name. It takes a position `i` and returns
`True` or `False`.

### Why it is correct: the invariant

An **invariant** is a statement that is true every time the loop comes back to its `while` line. This loop has
one, and it is worth knowing by heart:

**Every position to the left of `lo` fails the test. Every position from `hi` onwards passes it.**

```text
position     0  ...  lo-1 | lo  ...  hi-1 | hi  ...  n-1
test         no  no   no  |   not known   | yes  yes  yes
```

- **At the start** it claims nothing: no position is left of 0, and none is at `n` or beyond.
- **`hi = mid`** runs only when `mid` passes. The answers switch once, so everything right of `mid` passes too.
- **`lo = mid + 1`** runs only when `mid` fails. Then everything left of `mid` fails too.
- **At the end** `lo == hi`, so the part that is not known is empty: everything left of `lo` fails and
  everything from `lo` onwards passes. That makes `lo` the first position that passes. If `lo` is `n`, no
  position passes.

Here is the loop on that list with the test `nums[i] > 7`, one row per round:

| round | `lo` | `hi` | `mid` | `nums[mid]` | greater than 7? | move |
|---|---|---|---|---|---|---|
| 1 | 0 | 8 | 4 | 7 | no | `lo = 5` |
| 2 | 5 | 8 | 6 | 12 | yes | `hi = 6` |
| 3 | 5 | 6 | 5 | 9 | yes | `hi = 5` |
| end | 5 | 5 | | | | return 5 |

Look at round 1. The value at `mid` was a 7, and the search did not stop there: it looks for a boundary, not for
a value.

Now step through the same loop on another list. The shaded cells are the part that is not known yet: `lo` is
its first cell, and `hi` is the first cell after it. The view stops three times and asks where `lo` or `hi`
will be after the next line.

::: trace span=nums[lo:hi]
The test is "greater than `target`". Watch the shaded part: everything to its left has failed the test, and
everything to its right has passed it.

```python
nums = [1, 3, 3, 6, 6, 8, 9, 12]
target = 3
lo, hi = 0, len(nums)
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] > target:
        hi = mid  #? hi
    else:
        lo = mid + 1  #? lo
print(lo)
```

Three looks for eight values. At the end nothing is shaded: `lo` and `hi` meet at position 3, the first value
greater than 3. That position is also the number of values that are at most 3.
:::

::: predict
`first_true` returns the first position that passes a test. What do these three lines print?

```python
def first_true(n, ok):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

nums = [4, 8, 15, 16, 23, 42]
print(first_true(len(nums), lambda i: nums[i] >= 16))
print(first_true(len(nums), lambda i: nums[i] >= 100))
print(first_true(len(nums), lambda i: nums[i] >= 0))
```

16 is at position 3. No value is at least 100, so every look fails, `lo` climbs up to `hi`, and the result is 6:
`len(nums)`, one past the end. That is not a valid index, so test for it before you write `nums[result]`. Every
value is at least 0, so every look passes, `hi` comes down to `lo`, and the result is 0.
:::

## Why it always ends, and why the other pairing does not

Inside the loop `lo < hi`, and `//` rounds down. So `mid` is at least `lo` and **smaller than `hi`**:

- `hi = mid` makes `hi` smaller, because `mid < hi`.
- `lo = mid + 1` makes `lo` larger, because `mid >= lo`.

Whichever branch runs, the range from `lo` to `hi` loses at least one number, so the loop must end. It also
follows that `ok` is never called with `n`: `mid` stays below `hi`.

The two moves are a pair, and the pair fits the rounding. Change one part and the argument breaks. Suppose you
want the **last** position that passes a test whose answers run yes, ..., yes, no, ..., no. It is tempting to
write `lo = mid` ("`mid` passes, keep it") and `hi = mid - 1` ("`mid` fails, drop it"). Take the smallest range
that still needs a decision, two positions that both pass:

```text
lo = 0, hi = 1    mid = (0 + 1) // 2 = 0    position 0 passes    lo = mid = 0    nothing has changed
```

`mid` rounded down can be equal to `lo`, so `lo = mid` may move nothing, and the loop goes round for ever.

Run it. The loop below stops itself after five rounds so that you can see it stand still. Then change
`(lo + hi) // 2` to `(lo + hi + 1) // 2` and run again: `mid` is now rounded up, it can be equal to `hi` but
never to `lo`, and with that `mid` this pair of moves does shrink the range.

```python run
def last_true(n, ok):
    lo, hi = 0, n - 1
    for round_number in range(1, 6):    # a real `while lo < hi` would never stop here
        if lo >= hi:
            break
        mid = (lo + hi) // 2
        print(f"round {round_number}: lo={lo} hi={hi} mid={mid}")
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo

print("returned", last_true(2, lambda i: True))
```

The rule to take away: **`mid` rounded down goes with `lo = mid + 1` and `hi = mid`.** Whoever writes `lo = mid`
must round `mid` up. You will not need to in this lesson: a later section finds a last position without a
second loop.

::: quiz
This loop is meant to return the last position that passes a test whose answers run yes, ..., yes, no, ..., no.
Position 0 always passes. The call `last_true(2, lambda i: True)` never ends. Why?

```python
def last_true(n, ok):
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo
```

- [ ] `hi` starts at `n - 1`, and a range must start with `hi = n` :: The start is fine: the answer is one of the positions 0 to n - 1. Trace one round with `lo = 0` and `hi = 1`, and watch which variable fails to move.
- [ ] `hi = mid - 1` steps over the answer, so the loop cannot find it :: That move is safe: `mid` failed, so the answer lies to its left. And a jump too far would give a wrong result, not an endless loop.
- [x] `lo = mid` moves nothing when `mid` is equal to `lo` :: Right. With `lo = 0` and `hi = 1`, `mid` is 0: it is rounded down, so it can be equal to `lo`. With `lo = mid` the middle has to be rounded up: `(lo + hi + 1) // 2`.
- [ ] The condition `lo < hi` is wrong: it must be `lo <= hi` :: Then the loop would also run when a single position is left, so it would end less often, not more. The trouble is a round in which neither `lo` nor `hi` moves.
:::

## What it costs

Every round at least halves the part that is not known. So the number of rounds is about log₂ n, the number of
times n can be halved before nothing is left:

| n positions | rounds, at most |
|---|---|
| 1 000 | 10 |
| 1 000 000 | 20 |
| 1 000 000 000 | 30 |

For a million positions the loop runs 19 or 20 times, wherever the boundary is: 2²⁰ = 1 048 576 is the first
power of two above a million. In an interview say "**O(log n) calls of the test, O(1) extra space**". If one
call of the test costs more than O(1), multiply: the total is O(log n) times the cost of one call.

Run this to count the calls. Every call of the test adds one entry to `calls`. Then set `boundary` to 0 and
to `n`: the count of the scan follows the boundary, the count of the halving stays at 19 or 20.

```python run
def first_true_scan(n, ok):
    for i in range(n):
        if ok(i):
            return i
    return n

def first_true(n, ok):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

n = 1_000_000
boundary = 700_000
for search in (first_true_scan, first_true):
    calls = []                          # one entry for every call of the test

    def ok(i):
        calls.append(i)
        return i >= boundary

    answer = search(n, ok)
    print(f"{search.__name__}: answer {answer} after {len(calls)} calls of the test")
```

::: quiz
A test answers no, ..., no, yes, ..., yes along 1 000 000 positions, and one call of it takes a full second,
because it starts a slow machine. In the worst case, about how long does a binary search for the first yes need?

- [ ] About 12 days: every position has to be tested once :: That is a scan from the left when the boundary is at the far end: a million seconds. Halving does not test every position.
- [ ] About 6 days: half of the positions :: Half of the positions is what a scan needs on average. Binary search throws away half of what is left with every call, which makes far fewer calls.
- [x] About 20 seconds: one call for each halving :: A million can be halved about 20 times, and each round calls the test once.
- [ ] About 1 second: one call in the right place is enough :: One answer only says which half holds the boundary. It takes one call per halving to close in on it.
:::

## The last position that still passes: turn the test round

Many questions ask for a last position, not for a first one: the last value that is at most `target`, the last
day before a deadline. Their answers run the other way: yes, ..., yes, no, ..., no. Do not write a second loop
for them. **The last yes stands right before the first no.** So ask for the first no with the loop you already
trust, and subtract one.

"At most `target`" turned round is "greater than `target`":

```python
def last_at_most(nums, target):
    after = first_true(len(nums), lambda i: nums[i] > target)    # the first value that is too large
    return after - 1                                             # the position before it
```

On `nums = [2, 4, 7, 7, 7, 9, 12, 15]`:

| `target` | first position with a value greater than `target` | `last_at_most` | in words |
|---|---|---|---|
| 8 | 5 | 4 | the last 7 |
| 7 | 5 | 4 | the last 7 again: an equal value counts as "at most" |
| 99 | 8, which is `len(nums)` | 7 | the last position of the list |
| 1 | 0 | -1 | no value is at most 1 |

Take care with the last row. In Python `nums[-1]` is not an error: it is the last item of the list. A result of
-1 means "there is none", and you must test for it before you use the result as an index.

The same two boundaries count a value without any special case. The number of 7s is the first position with a
value greater than 7, minus the first position with a value of at least 7: 5 - 2 = 3. For a value that is not
in the list, both boundaries are the same position and the count is 0.

## `bisect` is this template with the test filled in

The two library functions of the sorting lesson are `first_true` with a fixed test:

| library call | its test | what it returns |
|---|---|---|
| `bisect.bisect_left(nums, x)` | `nums[i] >= x` | the first position whose value is at least `x` |
| `bisect.bisect_right(nums, x)` | `nums[i] > x` | the first position whose value is greater than `x` |

For a plain sorted list, call the library: it is tested and fast. Write the template yourself when the test is
anything else: a call to a function, a comparison with a neighbour, a calculation on `mid`. The next two lessons
are about such tests. Many interviewers also ask for the loop itself, which is one more reason to be able to
write it without hesitation.

::: predict
`nums` is sorted. What do these three lines print?

```python
import bisect

nums = [10, 20, 20, 30, 30, 30, 50]
after = bisect.bisect_right(nums, 30)
print(after - 1, after - bisect.bisect_left(nums, 30))
print(bisect.bisect_right(nums, 5) - 1)
print(bisect.bisect_right(nums, 40) - bisect.bisect_left(nums, 40))
```

The first value greater than 30 is at position 6, so the last position with a value of at most 30 is 5. The
first value that is at least 30 is at position 3, and 6 - 3 = 3 counts the 30s. No value is at most 5: the
boundary is 0, and the "last position" is -1, which means "none" and must not be used as an index. 40 is not in
the list, so both of its boundaries are position 6 and the count is 0.
:::

::: note Coming from Java or C++
`std::lower_bound` and `std::upper_bound` are the two fixed tests, as `bisect_left` and `bisect_right` are.
`std::partition_point` is the general template: it takes the test as a function, but it expects the answers the
other way round (yes first, then no) and returns the first position that says no. Java has no such function, so
there you write the loop. Two habits to adjust. `lo + (hi - lo) / 2` guards against the overflow of `lo + hi` in
a fixed-width `int`; Python's integers cannot overflow, so `(lo + hi) // 2` is safe. And -1 as a "not found"
value is more dangerous in Python: used as an index it does not crash, it reads the last item.
:::

## Your turn

::: arrange
`words` is sorted by length, shortest first. Build the function that returns the first position whose word has
at least `k` letters. The test is about the length of a word, not about the word.

```python
def first_long(words, k):
    lo, hi = 0, len(words)
    while lo < hi:
        mid = (lo + hi) // 2
        if len(words[mid]) >= k:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(first_long(["a", "to", "be", "tea", "four", "seven"], 3))
```
:::

::: exercise lbs01 complete
The template on something that is not a list: version numbers, and a check that is slow to run. The loop is
written for you. Fill in the starting range, the half to throw away, and what to return.
:::

::: exercise lbs02 write
Now the whole loop on your own. Find a boundary first, then work out what it tells you about the answer.
:::

::: explain
A binary search for the first position that passes a test keeps a range from `lo` to `hi` and starts with
`hi = n`, although `n` is not a valid position. Say what the loop knows, at the start of every round, about the
positions to the left of `lo` and about the positions from `hi` onwards. Then use that to explain why starting
with `hi = n` is right, and why the test is never called with `n`.
---
Every position to the left of `lo` fails the test, and every position from `hi` onwards passes it. Starting with
`hi = n` claims nothing, because there is no position from `n` onwards, and it keeps `n` in the range as the
answer "no position passes". The test is only called with `mid`, which is rounded down and so always smaller
than `hi`: it never reaches `n`. When `lo` meets `hi`, everything to the left fails and everything from there on
passes, so `lo` is the first position that passes, or `n` if there is none.
:::

## How to recognise it

Reach for the boundary template when the data is sorted and the question is about a place, not about a value:
"the first position where", "the last one before", "how many are smaller than", "how many lie between", "where
would it go". More generally, reach for it whenever a yes-or-no test can switch only once along a line of
candidates: the versions of a program, the days of a year, the positions of a sorted file. Say the test aloud
before you write the loop: "I am looking for the first position whose value is greater than x".

It does not apply when the answers can switch back. On a sorted list the test `nums[i] == target` says no, yes,
no, and on unsorted values a comparison with a target can say anything. Then scan, or sort first if there are
many questions to answer.

Next, use it under the clock in the gym: alg25 is the search for one exact value, and alg26 asks for both ends
of a run of equal values.
