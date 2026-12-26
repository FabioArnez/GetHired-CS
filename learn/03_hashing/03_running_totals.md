+++
id = "hash3"
title = "Running totals and a memory"
minutes = 45
tier = "core"
requires = ["hash2"]
leads_to = ["alg08", "alg06"]
summary = "Answer range-sum questions with one subtraction, and find a stretch with a given sum in one pass."
+++

**After this lesson you can** build a table of running totals for a list, read the sum of any stretch off it
with one subtraction, and combine it with a set or a dict to find a stretch with a given sum in one pass.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this program and work out the two lines it prints.

```python
nums = [3, 1, 4, 1, 5]
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)

print(prefix)
print(prefix[4] - prefix[1])
```

`prefix[-1]` is the last entry so far, so each round appends the previous entry plus the next value: 0, then 3,
then 3 + 1, and so on. The list holds the running total after 0, 1, 2, ... values. The subtraction takes the
total of the first four values (9) and removes the total of the first one (3). What is left is 1 + 4 + 1, the
sum of the values at positions 1, 2 and 3.
:::

## The slow way: adding up again for every question

A **stretch** of a list is a run of neighbouring values, what a slice `nums[i:j]` gives you: the values from
position `i` up to, but not including, position `j`. Interviewers call it a contiguous subarray.

Here is the problem. *You are given a list of n numbers, and then many questions of the form: what is the sum
of the stretch `nums[i:j]`?*

The direct answer is `sum(nums[i:j])`, which takes as many as n additions. That is fine for one question. For
q questions it is as many as n × q additions:

| n values | q questions | additions, at worst |
|---|---|---|
| 1 000 | 1 000 | 1 000 000 |
| 100 000 | 100 000 | 10 000 000 000 |

Most of that is repeated work. The questions overlap, and every question adds the shared values up again.

## The idea: add once, subtract for each question

**Build the table once.** Walk the list and write down the running total after each value. The table is called
`prefix` here, because the first k values of a list are a prefix of it, and `prefix[k]` is their sum.
Interviewers call the table a **prefix sum**.

```text
position           0     1     2     3     4
nums               3     1     4     1     5

k               0     1     2     3     4     5
prefix[k]       0     3     4     8     9    14
```

Read the picture like this. Each entry of the table sits in a gap between two values and holds the sum of
everything to its left. `prefix[0]` sits before the first value, where nothing is to its left, so it is 0.
`prefix[5]` sits after the last value and holds the total of the whole list. A list of n values has n + 1 gaps,
so the table has n + 1 entries.

**Subtract two entries.** The stretch `nums[i:j]` lies between gap `i` and gap `j`. Everything to the left of
gap `j`, minus everything to the left of gap `i`, is exactly the stretch:

```text
sum of nums[i:j]  =  prefix[j] - prefix[i]

sum of nums[1:4]  =  prefix[4] - prefix[1]
    1 + 4 + 1     =  (3 + 1 + 4 + 1) - 3     =  9 - 3  =  6
```

```python
def build_prefix(nums):
    prefix = [0]                         # the sum of the first 0 values
    for x in nums:
        prefix.append(prefix[-1] + x)    # the previous total plus the next value
    return prefix

def stretch_sum(prefix, i, j):           # the sum of nums[i:j]
    return prefix[j] - prefix[i]
```

Here is `build_prefix` on `[3, 1, 4, 1, 5]`, one row per round:

| `x` | `prefix[-1]` before | `prefix` afterwards |
|---|---|---|
| (start) | | [0] |
| 3 | 0 | [0, 3] |
| 1 | 3 | [0, 3, 4] |
| 4 | 4 | [0, 3, 4, 8] |
| 1 | 8 | [0, 3, 4, 8, 9] |
| 5 | 9 | [0, 3, 4, 8, 9, 14] |

And four questions answered from that table:

| stretch | its values | subtraction | sum |
|---|---|---|---|
| `nums[0:2]` | 3, 1 | `prefix[2] - prefix[0]` = 4 - 0 | 4 |
| `nums[1:4]` | 1, 4, 1 | `prefix[4] - prefix[1]` = 9 - 3 | 6 |
| `nums[4:5]` | 5 | `prefix[5] - prefix[4]` = 14 - 9 | 5 |
| `nums[2:2]` | none | `prefix[2] - prefix[2]` = 4 - 4 | 0 |

The numbers `i` and `j` are the same in the slice and in the subtraction, with no `+ 1` or `- 1` anywhere.

Now step through both halves on another list: first the table is built, then three questions are answered from
it. For each question the view shades the stretch `nums[i:j]` and draws `i` and `j` under the table as well.

::: trace span=nums[i:j]
While the table is built, the view asks three times for its newest entry. For each question it asks for the
answer: read the two entries of `prefix` at `i` and at `j`, and subtract.

```python
nums = [4, 2, 6, 1, 3]
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)  #? prefix[-1]
for i, j in [(1, 4), (0, 2), (3, 5)]:
    answer = prefix[j] - prefix[i]  #? answer
    print(i, j, answer)
```

Building the table took five additions, one for each value. After that every question cost one subtraction,
whether its stretch held two values or three. The same two numbers, `i` and `j`, marked the ends of the stretch
in `nums` and the two entries that were read in `prefix`.
:::

::: predict
`prefix[k]` holds the sum of the first `k` values of `nums`. Write the table down first, then work out the four
numbers this prints.

```python
nums = [2, 7, 1, 8, 2, 8]
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)

def stretch_sum(i, j):
    return prefix[j] - prefix[i]

print(stretch_sum(1, 4), stretch_sum(0, 6), stretch_sum(3, 3), stretch_sum(5, 6))
```

The table is `[0, 2, 9, 10, 18, 20, 28]`. `stretch_sum(1, 4)` is 18 - 2 = 16, the values 7, 1 and 8 at
positions 1 to 3: like the slice `nums[1:4]`, the stretch stops before position 4. `stretch_sum(0, 6)` is the
whole list. `stretch_sum(3, 3)` is an empty stretch, so 0. `stretch_sum(5, 6)` is the last value alone.
:::

::: quiz
A table is built so that `prefix[k]` is the sum of the first `k` values of `nums`, with `prefix[0] == 0`.
Which expression is the sum of the values at positions 2, 3 and 4, all three included?

- [ ] `prefix[4] - prefix[2]` :: `prefix[4]` covers the first four values, which are positions 0 to 3. Position 4 is not in it yet, so this gives positions 2 and 3 only.
- [ ] `prefix[4] - prefix[1]` :: This takes away position 0 only and stops after position 3, so it is the sum of positions 1 to 3: three values, but one place too far to the left.
- [x] `prefix[5] - prefix[2]` :: Yes. `prefix[5]` covers positions 0 to 4 and `prefix[2]` takes away positions 0 and 1. It is the slice `nums[2:5]`: when the last position is included, the right-hand index is one more than that position.
- [ ] `prefix[5] - prefix[3]` :: `prefix[3]` covers positions 0, 1 and 2, so position 2 is taken away as well. This leaves positions 3 and 4.
:::

### What the leading 0 buys

Suppose you leave the 0 out and keep only the totals up to and including each position. For `[3, 1, 4, 1, 5]`
that is `[3, 4, 8, 9, 14]`. The sum of `nums[i:j]` is then `totals[j - 1] - totals[i - 1]`, and for a stretch
that starts at position 0 the code reads `totals[-1]`. Python does not complain: a negative index counts from
the end, so `totals[-1]` is 14, the last entry, and the result is a wrong number instead of an error.

A stretch that starts at position 0 has nothing before it to subtract, and that table has no entry that says
"nothing". `prefix[0]` is that entry. With it, the slice and the subtraction use the same two numbers and no
case is special.

## What it costs

Run this to see both ways answer the same 2000 questions. Then double both numbers, to `40000` and `4000`, and
run again: the first time grows about fourfold, the second about twofold.

```python run
import time

nums = list(range(20000))
questions = []
for i in range(2000):
    questions.append((i, len(nums) - i))    # long stretches that overlap

start = time.perf_counter()
slow = []
for i, j in questions:
    slow.append(sum(nums[i:j]))             # adds the whole stretch up, every time
print(f"adding up every time: {(time.perf_counter() - start) * 1000:.1f} ms")

start = time.perf_counter()
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)           # build the table once
fast = []
for i, j in questions:
    fast.append(prefix[j] - prefix[i])      # one subtraction for each question
print(f"table, then subtract: {(time.perf_counter() - start) * 1000:.1f} ms")

print(slow == fast)
```

- **Building the table:** one pass, O(n) time, and O(n) extra space for its n + 1 numbers.
- **Each question:** one subtraction, O(1).

So q questions cost O(n + q) in place of O(n × q). In an interview: "I pay O(n) time and space once to build
prefix sums, and then every range sum is O(1)."

Two limits. For a single question the table gains nothing: building it costs at least as much as adding the
stretch up directly. And the table describes the list as it was when you built it: change one value, and every
entry after it is wrong.

## A stretch with a given sum: the table meets the memory

Now a different kind of problem. *Is there a stretch of one or more values that adds up to exactly zero?* The
values may be negative.

With the table you can test any stretch in one step, but a list of n values has about n²/2 stretches to test.
Look at what the test is, though:

```text
sum of nums[i:j] == 0
    means   prefix[j] - prefix[i] == 0
    means   prefix[i] == prefix[j]
```

A zero stretch exists exactly when **two entries of the table are equal**. "Does any value occur twice in this
list?" is the first problem of this module, and one pass with a set solved it. The only new thing is what the
set remembers: running totals.

So the two questions from that lesson have short answers here. *What completes an answer?* An earlier running
total equal to the current one. *What must I remember?* Every running total so far, including the 0 from
before the first value. The four parts follow.

1. **Create the memory.** A set of the running totals passed so far. It starts as `{0}`, not empty, because
   `prefix[0] = 0` is an entry of the table too.
2. **Walk the input once**, keeping the running total in one variable. The table itself is never stored: the
   set holds its earlier entries, and the variable holds the current one.
3. **Ask the memory first.** Have I seen this running total before?
4. **Then remember the current running total.**

Run it. Then change `{0}` to `set()` and run again: one of the three answers changes. The section after the
trace table says which one, and why.

```python run
def has_zero_stretch(nums):
    seen = {0}               # 1. create the memory: before any value, the total is 0
    total = 0
    for x in nums:           # 2. walk the input once
        total += x           #    the running total after this value
        if total in seen:    # 3. ask the memory first
            return True
        seen.add(total)      # 4. then remember the current total
    return False

print(has_zero_stretch([4, -1, 2, -1, 6]))
print(has_zero_stretch([1, 2, 3]))
print(has_zero_stretch([2, -2, 5]))
```

Here is the loop on `[4, -1, 2, -1, 6]`:

| `x` | `total` | is `total` in `seen`? | `seen` afterwards |
|---|---|---|---|
| (start) | 0 | | {0} |
| 4 | 4 | no | {0, 4} |
| -1 | 3 | no | {0, 4, 3} |
| 2 | 5 | no | {0, 4, 3, 5} |
| -1 | 4 | **yes**, return `True` | |

The total was 4 after one value and 4 again after four values. So the values in between, -1, 2 and -1, added
nothing: they are the zero stretch `nums[1:4]`.

Now step through the same function on another list. Watch the 0 that is in the set before the first value is
read.

::: trace
Each round changes `total` and then asks the set one question. The view asks for the new total, and for the
set after each `add`.

```python
def has_zero_stretch(nums):
    seen = {0}
    total = 0
    for x in nums:
        total += x  #? total
        if total in seen:
            return True
        seen.add(total)  #? seen
    return False

print(has_zero_stretch([3, -1, -2, 5]))
```

After three values the running total was 0 again, and 0 was in the set from before the loop began. So the first
three values, 3, -1 and -2, add up to zero: a stretch that starts at position 0. The 5 was never read.
:::

### Why the memory starts with 0 in it

Take `[2, -2, 5]`. The running totals are 2, 0 and 5. No two of them are equal, so a memory that starts empty
answers `False`. Yet `nums[0:2]` is 2 + -2, which is 0.

Put the leading 0 back and the table is 0, 2, 0, 5: its first and third entries are equal. The stretch starts
at position 0, so the entry it needs is `prefix[0]`, the total before any value was read. No round of the loop
produces that entry. You have to put it into the memory yourself.

Without it, the code misses every stretch that starts at the very beginning of the list, and only those. That
makes the mistake hard to notice, because most inputs still give the right answer.

::: quiz
This function should return `True` when some stretch of one or more neighbouring values adds up to zero. For
which input does it return the wrong answer?

```python
def has_zero_stretch(nums):
    seen = set()
    total = 0
    for x in nums:
        total += x
        if total in seen:
            return True
        seen.add(total)
    return False
```

- [x] `[1, 2, -3, 4]` :: Yes. The running totals are 1, 3, 0, 4 and none repeats, so it returns `False`. But 1 + 2 - 3 is 0. That stretch starts at position 0, and the total it has to match is the 0 from before the first value, which was never put into the set. Starting with `seen = {0}` repairs it.
- [ ] `[4, -1, 2, -1, 6]` :: The running totals are 4, 3, 5, 4. The second 4 is found in the set, so it returns `True`, and that is right: -1, 2, -1 add up to zero. This stretch starts at position 1.
- [ ] `[5, 0, 1]` :: The running totals start 5, 5, because the 0 leaves the total unchanged. The second 5 is found, so it returns `True`, and that is right: the single 0 is a zero stretch.
- [ ] `[1, 2, 3]` :: The running totals 1, 3, 6 are all different, and no stretch adds up to zero. It returns `False`, and that is right.
:::

## Any target, not only zero

Replace the 0 by any target and redo the same steps:

```text
sum of nums[i:j] == target
    means   prefix[j] - prefix[i] == target
    means   prefix[i] == prefix[j] - target
```

Standing at the current position with the running total `total`, *what completes an answer* is an earlier
running total equal to `total - target`. Only part 3 changes: the question for the memory becomes
`total - target in seen`.

It is the move you make when you look for two values that add up to a target and ask the memory for the
partner `target - x`. Here the two things being matched are running totals, and the order of the subtraction
is fixed: the current total minus the target.

Here is the search for a stretch that adds up to 6 in `[1, 4, 2, 3]`:

| `x` | `total` | `total - 6` | is it in `seen`? | `seen` afterwards |
|---|---|---|---|---|
| (start) | 0 | | | {0} |
| 1 | 1 | -5 | no | {0, 1} |
| 4 | 5 | -1 | no | {0, 1, 5} |
| 2 | 7 | 1 | **yes** | |

The total was 1 after one value and is 7 after three. So the two values in between, 4 and 2, add up to 6.

Asking before remembering still matters. With a target of 0 the code looks up `total` itself, and a total that
had already been added would find itself: a stretch with no values in it.

::: predict
`seen` holds the running totals passed so far, and `enumerate(nums, start=1)` numbers the values from 1, so `j`
is how many values have been read. Trace this with one row per round: the value, the running total, and the
number the code looks up.

```python
def where_it_ends(nums, target):
    seen = {0}
    total = 0
    for j, x in enumerate(nums, start=1):
        total += x
        if total - target in seen:
            return j
        seen.add(total)
    return None

print(where_it_ends([2, 3, 1, 4, 5], 8), where_it_ends([2, 3, 1, 4, 5], 7))
```

The function returns how many values have been read when a stretch that adds up to `target` is first
completed. For the target 8 the running totals are 2, 5, 6, 10. After four values the code looks up 10 - 8 = 2,
which was the total after one value, so the three values in between (3, 1 and 4) add up to 8 and it returns 4.
For the target 7 it looks up -5, -2, -1, 3 and 8 in turn. None of them is an earlier total, so no stretch adds
up to 7 and the function returns `None`.
:::

### What the one-pass search costs

- **Time:** one pass, and each round does one lookup and one add, each O(1) on average. Total **O(n)**.
- **Space:** the memory can hold n + 1 totals. **O(n)** extra memory.

Trying every stretch is O(n²), even with the table. It is the trade of this whole module: memory paid, time
saved.

## Harder: the longest stretch that adds up to zero

A set can say that a running total was seen. For the **longest** zero stretch you also need to know **where**
it was seen. When "yes" is not enough, the memory becomes a dict: its key is what you ask about, a running
total, and its value is what you need when the answer is yes, the place where that total occurred.

"Place" means how many values had been read at that moment, which is the index `k` of that entry in the table.
So the memory starts as `{0: 0}`: the total 0, after 0 values. If a total occurs after `i` values and again
after `j` values, the stretch between the two places is `nums[i:j]`, and its length is `j - i`.

One decision is left. A total can occur many times, so which place do you keep? The longest stretch has the
earliest start, so keep the **first** place and never overwrite it.

```python
def longest_zero_stretch(nums):
    first = {0: 0}                           # 1. the memory: total -> first place it occurred
    total = 0
    best = 0
    for j, x in enumerate(nums, start=1):    # 2. one pass; j = how many values have been read
        total += x
        if total in first:                   # 3. ask the memory first
            best = max(best, j - first[total])
        else:
            first[total] = j                 # 4. then remember, the first time only
    return best
```

Here it is on `[1, 2, -3, 3, -1, -2, 5]`:

| `j` | `x` | `total` | is `total` in `first`? | stretch found | `best` |
|---|---|---|---|---|---|
| 1 | 1 | 1 | no, store place 1 | | 0 |
| 2 | 2 | 3 | no, store place 2 | | 0 |
| 3 | -3 | 0 | yes, first at place 0 | `nums[0:3]`, length 3 | 3 |
| 4 | 3 | 3 | yes, first at place 2 | `nums[2:4]`, length 2 | 3 |
| 5 | -1 | 2 | no, store place 5 | | 3 |
| 6 | -2 | 0 | yes, first at place 0 | `nums[0:6]`, length 6 | 6 |
| 7 | 5 | 5 | no, store place 7 | | 6 |

Rounds 3 and 6 both use the entry `0: 0` that was in the memory from the start. The cost is the same as for
the set: O(n) time and O(n) space.

::: predict
This function returns the bounds `(i, j)` of the longest stretch `nums[i:j]` that adds up to zero. Keep the dict
on paper, one row per round, and work out what it prints.

```python
def longest_zero_stretch(nums):
    first = {0: 0}
    total = 0
    best = (0, 0)
    for j, x in enumerate(nums, start=1):
        total += x
        if total not in first:
            first[total] = j
        elif j - first[total] > best[1] - best[0]:
            best = (first[total], j)
    return best

print(longest_zero_stretch([1, -1, 3, 2, -2, 4, -4, 1]))
```

The running totals are 1, 0, 3, 5, 3, 7, 3, 4. The total 0 comes back after two values, which gives `(0, 2)`.
The total 3 first occurs after three values and comes back after five and after seven. The dict keeps the
first place, 3, so the last return gives the stretch `nums[3:7]`: the values 2, -2, 4 and -4. Had the entry
been overwritten at round 5, the last return would have given only `nums[5:7]`, which is no longer than
`nums[0:2]`, and the answer would have stayed `(0, 2)`.
:::

::: note Coming from NumPy or itertools
`np.cumsum(nums)` returns the running totals **without** the leading 0, so its entry `k` is the sum up to and
including position `k`. For range sums, put the 0 in front yourself. In plain Python,
`list(itertools.accumulate(nums, initial=0))` builds exactly the table of this lesson, leading 0 included.
:::

::: note Coming from Java or C++
There, reading index -1 of an array is an exception or undefined behaviour. In Python it is the last element,
so an off-by-one at the left edge gives a wrong number and no crash. In the other direction Python is kinder:
its integers never overflow, whereas a running total of many large values needs a `long` in those languages.
:::

## Your turn

::: arrange
Build a function that answers a list of questions `(i, j)`, each asking for the sum of `nums[i:j]`. It builds
the table once and then subtracts once for each question.

```python
def stretch_sums(nums, questions):
    prefix = [0]
    for x in nums:
        prefix.append(prefix[-1] + x)
    answers = []
    for i, j in questions:
        answers.append(prefix[j] - prefix[i])
    return answers

print(stretch_sums([3, 1, 4, 1, 5], [(0, 2), (1, 4), (2, 5)]))
```
:::

::: exercise lhash05 complete
The two loops are written for you. Fill in the line that extends the table and the subtraction that answers a
question. Two things differ from the lesson: what the table adds up, and which ends a question includes.
:::

::: exercise lhash06 write
Now the one-pass search on your own. Before you write, decide what completes an answer, what you must
remember, and which place to keep when a running total occurs more than once.
:::

::: explain
A list may contain negative numbers. To find out whether some stretch of neighbouring values adds up to
`target`, a one-pass solution keeps the running total `total` and a set of the earlier running totals, and at
each position asks whether `total - target` is in the set. Why does that question find such a stretch, and why
must the set start with 0 in it?
---
The sum of a stretch is the running total at its end minus the running total right before its start. So a
stretch that ends at the current position adds up to `target` exactly when some earlier running total equals
`total - target`. That is one value, known in advance, so a set can answer in one step and nobody has to try
every start. The 0 is the running total before the first value: without it, a stretch that starts at position
0 has nothing to match, and for example `[3, 4]` with target 3 would be missed.
:::

## How to recognise it

Reach for a table of running totals when a problem asks for the sum of a range many times, or when the slow
solution keeps adding up the same neighbouring values. Add a memory of earlier totals when the problem asks
for a stretch (a "contiguous subarray") **with a given sum**, above all when the values may be negative. The
four parts are the ones you know. What you remember is the running total, and the memory starts with the
total 0 already in it.

The table does not help when the thing asked about a stretch cannot be undone by subtracting. The largest
value of a stretch is an example: the largest of the first j values and the largest of the first i values do
not tell you the largest value between them.

A running value does not have to be a sum, though. A running count, a running product and a running maximum
are all built the same way, and nothing says that the walk must start at the left.

Next, in the gym: alg08 asks **how many** stretches add up to a target. The pass is the one from this lesson,
and it is for you to decide what the memory must hold. alg06 uses running values that are not sums, under a
rule that takes the "undo" step away from you.
