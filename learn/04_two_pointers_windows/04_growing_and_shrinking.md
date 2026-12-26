+++
id = "win2"
title = "A window that grows and shrinks"
minutes = 45
tier = "core"
requires = ["win1", "pyds3"]
leads_to = ["alg15", "alg16", "alg17"]
summary = "Find the longest or the shortest stretch that satisfies a condition in O(n), with two ends that only move forward."
+++

**After this lesson you can** find the longest (or the shortest) stretch that satisfies a condition in O(n):
the right end moves one step at a time, the left end moves forward while the window breaks the condition (or,
for "shortest", while it still satisfies it), and neither end ever moves back.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Trace this program on paper, one row per round of the `for` loop: `right`, then `left`, `total` and `best`
after that round. What does it print?

```python
nums = [4, 2, 1, 5, 1, 1, 2]
budget = 5
left = 0
total = 0
best = 0
for right in range(len(nums)):
    total += nums[right]
    while total > budget:
        total -= nums[left]
        left += 1
    best = max(best, right - left + 1)
print(best)
```

`total` is always the sum of the values from position `left` to position `right`. Each round takes one more
value in on the right, and the `while` loop then drops values on the left until the total is at most 5 again.
`best` is the largest number of values the stretch ever held: 3, for the values 1, 1, 2 at the end. No four
neighbours in this list add up to 5 or less.
:::

## The slow way: try every stretch

A **stretch** of a list is a run of neighbouring values (a contiguous subarray), and a **window** is a stretch
that you move along the list. A window of fixed size answers questions about every k values in a row. In the
next problem no length is given, because the length is the question.

*A list holds positive numbers. What is the length of the longest stretch whose sum is at most `budget`?*

The direct way tries every start, and from each start it walks to the right for as long as the sum fits:

```python
def longest_within_slow(nums, budget):
    best = 0
    for start in range(len(nums)):
        total = 0
        for end in range(start, len(nums)):
            total += nums[end]
            if total > budget:
                break
            best = max(best, end - start + 1)
    return best
```

When long stretches fit, the inner loop is long for every start. If the whole list fits the budget, the inner
loop always runs to the end of the list, which is n + (n - 1) + ... + 1 additions:

| n values | additions when the whole list fits |
|---|---|
| 1 000 | about 500 000 |
| 100 000 | about 5 000 000 000 |

Look at what is repeated. Suppose the walk from `start` got as far as position `end` before the sum went over
the budget. The stretch from `start + 1` to `end` is a part of that one, so it fits as well. The slow version
throws that knowledge away: it goes back to `start + 1` and adds the same values up again.

The program in the opening question does the same job in one pass. Run both. Then change `3000` to `6000` and
run again: the slow one takes about four times as long, the fast one about twice.

```python run
import time

def longest_within_slow(nums, budget):
    best = 0
    for start in range(len(nums)):
        total = 0
        for end in range(start, len(nums)):
            total += nums[end]
            if total > budget:
                break
            best = max(best, end - start + 1)
    return best

def longest_within(nums, budget):
    left = 0
    total = 0
    best = 0
    for right in range(len(nums)):
        total += nums[right]
        while total > budget:
            total -= nums[left]
            left += 1
        best = max(best, right - left + 1)
    return best

n = 3000
nums = [1 + i % 3 for i in range(n)]    # 1, 2, 3, 1, 2, 3, ...
budget = n // 2
for f in (longest_within_slow, longest_within):
    start = time.perf_counter()
    answer = f(nums, budget)
    print(f"{f.__name__}: answer {answer}, {(time.perf_counter() - start) * 1000:.1f} ms")
```

## The idea: grow on the right, shrink on the left

Keep one window, from position `left` to position `right`, both included. Keep its **window state** too: what
you must know about the items in the window to check the condition. Here the state is their sum. The window
is **valid** when it satisfies the condition, here `total <= budget`.

Each round of the loop has three steps.

1. **Grow.** `right` moves one step, and the item at `right` is taken into the window state.
2. **Shrink.** While the window is not valid, the item at `left` is taken out of the window state and `left`
   moves one step.
3. **Record.** The window is valid now, and it is the longest valid window that ends at `right`. Compare its
   length, `right - left + 1`, with the best so far.

```python
def longest_within(nums, budget):
    left = 0
    total = 0                               # the window state: the sum of nums[left..right]
    best = 0
    for right in range(len(nums)):
        total += nums[right]                # 1. grow
        while total > budget:               # 2. shrink, while the window is not valid
            total -= nums[left]
            left += 1
        best = max(best, right - left + 1)  # 3. record
    return best
```

Here it is on `[2, 3, 4, 1, 1, 2]` with `budget = 5`, one row per round:

| `right` | enters | leaves | `left` afterwards | `total` | length | `best` |
|---|---|---|---|---|---|---|
| 0 | 2 | | 0 | 2 | 1 | 1 |
| 1 | 3 | | 0 | 5 | 2 | 2 |
| 2 | 4 | 2, then 3 | 2 | 4 | 1 | 2 |
| 3 | 1 | | 2 | 5 | 2 | 2 |
| 4 | 1 | 4 | 3 | 2 | 2 | 2 |
| 5 | 2 | | 3 | 4 | 3 | 3 |

Three things to read off the table. In round 2 one item entered and two left: the shrink step is a loop, and
it runs as often as it has to. The length of a window from `left` to `right`, both included, is
`right - left + 1`. And `best` never goes down: after round 2 the window holds one item only, and `best`
keeps the 2 it had.

A single value that is larger than the whole budget needs no special case. The shrink step removes that value
as well. Then `left` is `right + 1` and the window is empty: its total is 0, and so is its length
`right - left + 1`. The loop stops there by itself, because an empty window fits any budget of 0 or more.

Now step through it on another list. The view stops before the first three records and asks for `best`, and
before the first three removals and asks for the new total.

::: trace span=nums[left..right]
The shaded window gains a cell on the right in every round. It loses cells on the left only while its total
is over the budget of 5.

```python
nums = [3, 1, 2, 4, 1, 1, 1]
budget = 5
left = 0
total = 0
best = 0
for right in range(len(nums)):
    total += nums[right]
    while total > budget:
        total -= nums[left]  #? total
        left += 1
    best = max(best, right - left + 1)  #? best
print(best)
```

Neither marker ever moved to the left. `right` made 7 steps and `left` made 4, in a loop that looks as if it
could take 7 × 7.
:::

## A loop inside a loop, and still O(n)

A `while` loop inside a `for` loop looks like O(n²). It is not, and you should be able to say why.

Do not ask how often the `while` loop can run in one round. Ask how often it runs **over the whole run**.
Every pass of the `while` loop moves `left` one step to the right. `left` starts at 0, never moves back, and
never gets further than one place past `right`. So over the whole run it moves at most n times, however
those moves are spread over the rounds.

Said from the point of view of the items: each position enters the window once, when `right` reaches it, and
leaves at most once, when `left` passes it. That is at most 2n steps in all: **O(n)** time. The state here is
one number: **O(1)** extra space.

Run this. The list is 999 ones followed by one value that is too large for the budget, so the last round has
to empty the whole window. The three numbers are the grow steps, the shrink steps of the whole run, and the
largest number of shrink steps in a single round. Then put `[3, 1, 2] * 300` and a budget of 4 in the last
line: the shrink steps are spread over many rounds, and their total still does not pass the grow steps.

```python run
def count_moves(nums, budget):
    left = 0
    total = 0
    grows = 0
    shrinks = 0
    longest_shrink = 0
    for right in range(len(nums)):
        total += nums[right]
        grows += 1
        before = left
        while total > budget:
            total -= nums[left]
            left += 1
            shrinks += 1
        longest_shrink = max(longest_shrink, left - before)
    return grows, shrinks, longest_shrink

print(count_moves([1] * 999 + [1000], 999))
```

In an interview: "the inner loop looks nested, but `left` only moves forward, so over the whole run it makes
at most n steps. Each element enters the window once and leaves at most once: O(n) time."

::: quiz
What is the time complexity of this function for a list of n positive numbers?

```python
def longest_within(nums, budget):
    left = 0
    total = 0
    best = 0
    for right in range(len(nums)):
        total += nums[right]
        while total > budget:
            total -= nums[left]
            left += 1
        best = max(best, right - left + 1)
    return best
```

- [ ] O(n²), because the `while` loop can run n times and it sits inside a `for` loop of n rounds :: It can run n times in one round, but not in every round. Each pass moves `left` one step forward, and `left` never moves back. How many passes can there be over the whole run?
- [ ] O(n), but only for inputs where the `while` loop runs at most once per round :: A single round may remove many items. Those items are gone for good, so the rounds after it have that much less to remove. Count the removals of the whole run.
- [x] O(n), because over the whole run the `while` loop removes at most n items :: Right. Each position enters once and leaves at most once, so the two loops together do at most 2n steps.
:::

## What the window state can be

The three steps never change. What changes from problem to problem is the condition, and with it the state:
the least you must keep to check the condition in O(1), and something you can correct when one item enters or
leaves.

| the window is valid when | window state | grow | shrink |
|---|---|---|---|
| its sum is at most `budget` | a number: the sum | add the entering item | subtract the leaving item |
| it holds at most two different values | a dict of counts; `len(counts)` is the number of different values | the item's count goes up by one | the item's count goes down by one, and a count of 0 is deleted |

A third common state is a plain count of the items of one kind in the window.

The second row as code. *What is the length of the longest stretch that holds at most two different values?*

```python
def longest_two_values(nums):
    counts = {}                             # the window state: value -> copies in the window
    left = 0
    best = 0
    for right in range(len(nums)):
        x = nums[right]
        counts[x] = counts.get(x, 0) + 1    # 1. grow
        while len(counts) > 2:              # 2. shrink, while the window is not valid
            out = nums[left]
            counts[out] -= 1
            if counts[out] == 0:
                del counts[out]             #    a count of zero must go
            left += 1
        best = max(best, right - left + 1)  # 3. record
    return best
```

`counts.get(x, 0)` gives 0 for a value that is not in the dict yet. The deletion matters for the same reason
as in a window of fixed size: `len(counts)` must count only the values that are still in the window. A key
left behind with the count 0 would make the window look as if it held three values for ever.

The time is still O(n): each position enters once and leaves at most once, with O(1) dict work each time. The
dict here never holds more than three keys.

::: predict
`counts` maps each value in the window to its number of copies there. Keep the window and the dict on paper,
one row per round, and work out what this prints.

```python
def longest_two_values(nums):
    counts = {}
    left = 0
    best = 0
    for right in range(len(nums)):
        x = nums[right]
        counts[x] = counts.get(x, 0) + 1
        while len(counts) > 2:
            out = nums[left]
            counts[out] -= 1
            if counts[out] == 0:
                del counts[out]
            left += 1
        best = max(best, right - left + 1)
    return best

print(longest_two_values([4, 4, 7, 4, 9, 9, 7, 9, 9]))
```

The window grows to 4, 4, 7, 4. Then the first 9 makes three different values. The loop removes a 4, the
next 4 and then the 7: only when the 7 has left, and its key has been deleted, are two keys left, and the
window is 4, 9. The second 9 gives 4, 9, 9. The 7 at position 6 pushes that last 4 out, and from there the
window grows to 9, 9, 7, 9, 9, which is 5 long.
:::

## The other template: the shortest valid stretch

*A list holds positive numbers. What is the length of the shortest stretch whose sum is at least `target`?*
Take `target` to be at least 1, and let the answer be 0 when even the whole list falls short.

Now a valid window is one that is large enough, and you want it small. Everything turns round. Growing is
what makes a window valid. Shrinking is how you look for a better answer, and it is also what breaks
validity. So the loop shrinks **while the window is valid**, and it records each valid window before it takes
an item out.

1. **Grow.** As before.
2. **While the window is valid: record, then shrink.** Record the length of the window as it is. Then take
   the item at `left` out and move `left`, to try a shorter one.

```python
def shortest_reaching(nums, target):
    left = 0
    total = 0
    best = len(nums) + 1                        # longer than any stretch: nothing found yet
    for right in range(len(nums)):
        total += nums[right]                    # 1. grow
        while total >= target:                  # 2. while the window is valid:
            best = min(best, right - left + 1)  #    record,
            total -= nums[left]                 #    then shrink
            left += 1
    if best > len(nums):
        return 0                                # no window was ever valid
    return best
```

The two templates side by side:

```text
longest valid stretch                   shortest valid stretch
---------------------                   ----------------------
grow                                    grow
while the window is NOT valid:          while the window IS valid:
    shrink                                  record
record                                      shrink
```

The difference is where the record step sits. In the "longest" template the loop ends when the window has
become valid, so you record after the loop. In the "shortest" template the loop ends when the window has
stopped being valid. After the loop there is nothing left to record: every valid window was recorded inside.

Here is `shortest_reaching` on `[1, 4, 2, 3, 1, 6]` with `target = 7`:

| `right` | enters | valid windows recorded (their lengths) | `left` afterwards | `total` afterwards | `best` |
|---|---|---|---|---|---|
| 0 | 1 | none | 0 | 1 | none yet |
| 1 | 4 | none | 0 | 5 | none yet |
| 2 | 2 | positions 0 to 2 (3) | 1 | 6 | 3 |
| 3 | 3 | positions 1 to 3 (3) | 2 | 5 | 3 |
| 4 | 1 | none | 2 | 6 | 3 |
| 5 | 6 | positions 2 to 5 (4), 3 to 5 (3), 4 to 5 (2) | 5 | 6 | 2 |

The cost argument does not change: `left` only moves forward, so the run is O(n).

Step through the shortest template on another list. The view stops before the first three records.

::: trace span=nums[left..right]
Watch the order inside the `while` loop: the window is measured while its total is still at least 5, and only
then does it lose its left cell.

```python
nums = [2, 1, 4, 1, 3]
target = 5
left = 0
total = 0
best = len(nums) + 1
for right in range(len(nums)):
    total += nums[right]
    while total >= target:
        best = min(best, right - left + 1)  #? best
        total -= nums[left]
        left += 1
print(best)
```

Every time the `while` loop ended, the shaded window was too small to be an answer: its total was 4, then 1.
That is why this template records inside the loop and not after it.
:::

::: quiz
This function should return the length of the shortest stretch of positive numbers whose sum is at least
`target`. The record step has been written after the `while` loop. What does
`shortest_reaching([2, 1, 4], 4)` return?

```python
def shortest_reaching(nums, target):
    left = 0
    total = 0
    best = len(nums) + 1
    for right in range(len(nums)):
        total += nums[right]
        while total >= target:
            total -= nums[left]
            left += 1
        best = min(best, right - left + 1)
    return best
```

- [ ] 1 :: That is the right answer to the problem: the 4 on its own. This code does not find it. Trace the last round: where is `left` when the `while` loop ends, and what does the next line measure?
- [x] 0 :: Yes. The loop runs while the window is valid, so when it ends the window has become too small. In the last round it has been emptied, and the code measures that empty window. Even round 0 records the stretch 2, which does not reach 4.
- [ ] 3 :: The whole list does reach 4, but it is never measured. By the time the record line runs, the `while` loop has already taken items out.
- [ ] 4 :: `best` starts at 4 to mean "nothing found yet", but the record line runs in every round and makes it smaller in the very first one.
:::

## When a window works at all

Both templates lean on one property of the condition: **growing the window can only break validity, and
shrinking can only restore it.** For the "shortest" template read it the other way round: growing can only
make a window valid, and shrinking can only end that.

Take "the sum is at most `budget`" with positive numbers. A new item makes the sum larger: that can break a
valid window and can never repair a broken one. Removing an item makes the sum smaller: that can repair, and
can never break.

This property is the reason `left` never has to move back. When `right` moves on, could the best stretch
start somewhere to the left of `left`? No. Every start to the left of `left` was given up because the stretch
from there was already over the budget at some earlier `right`. Growing cannot repair that, so those
stretches are over the budget for every later `right` as well.

Take the property away and the window returns wrong answers without any error. Negative numbers do that to a
sum.

::: predict
This is the window for "the longest stretch whose sum is at most `budget`". The second list contains a
negative number. Work out the two numbers the program prints, and then check the second one against the
stretches of that list.

```python
def longest_within(nums, budget):
    left = 0
    total = 0
    best = 0
    for right in range(len(nums)):
        total += nums[right]
        while total > budget:
            total -= nums[left]
            left += 1
        best = max(best, right - left + 1)
    return best

print(longest_within([5, 2, 4], 3), longest_within([5, 2, -4], 3))
```

The first answer is right: only the 2 on its own fits a budget of 3. The second answer is wrong. The whole
list adds up to 5 + 2 - 4 = 3, which fits, so the longest stretch has length 3. The window gave up the 5 in
round 0, as soon as it broke the budget. That is safe only when later values cannot bring the sum back down.
:::

With negative numbers in the list, a sum is not a condition of this kind, and the window is the wrong tool.
When the question is about a stretch with an exact sum, a running total together with a set or dict of the
running totals seen so far works with any numbers.

::: note Coming from Java or C++
The loop is the one you know, with `left += 1` where you would write `left++`. Two habits cost time in
Python. A window over a string needs no copy: read `s[right]` and `s[left]` and keep the two ends as numbers.
Writing `s[left:right + 1]` inside the loop builds a new string of the window's length in every round, which
can turn O(n) into O(n²). And a `Counter` (a dict made for counting) gives 0 for a missing key, but it keeps a
key whose count has dropped to 0, so `len(counter)` is the number of different values in the window only if
you delete those keys yourself.
:::

## Your turn

::: arrange
Build a function for a list of positive whole numbers: the length of the longest stretch whose product is at
most `limit`. The state is the product of the window, and an item is taken out by dividing.

```python
def longest_small_product(nums, limit):
    left = 0
    product = 1
    best = 0
    for right in range(len(nums)):
        product *= nums[right]
        while product > limit:
            product //= nums[left]
            left += 1
        best = max(best, right - left + 1)
    return best

print(longest_small_product([2, 5, 1, 3, 4, 2], 12))
```
:::

::: exercise lwin03 complete
The loop and the record step are written for you. Fill in the grow step and the shrink step. The state is a
count this time, and not every item changes it.
:::

::: exercise lwin04 write
Now a whole window on your own. Decide three things before you write: when a window is valid, which state
lets you check that in one step, and which of the two templates the question needs.
:::

::: explain
A window grows on the right and shrinks on the left to find the longest stretch of positive numbers whose sum
is at most a budget. When `right` moves on, `left` stays where it is: the code never goes back to try an
earlier start. Why can no longer valid stretch be missed that way? And why does the argument fail when the
list may contain negative numbers?
---
Every start to the left of `left` was dropped because the stretch from it to some earlier `right` was over
the budget. With positive numbers a stretch only gets heavier as it grows, so the stretch from such a start
is over the budget for every later `right` as well, and going back could not find anything. A negative number
breaks that: a stretch that was over the budget can come back under it later. On `[5, 2, -4]` with a budget
of 3 the window drops the 5 at once and reports 2, although the whole list fits.
:::

## How to recognise it

Reach for this window when a problem asks for the **longest** or the **shortest stretch** (a substring, a
contiguous subarray) that satisfies a condition, and the condition only gets worse as the stretch grows, or
only gets better: "at most k ...", "no more than ...", "at least ...", "contains all of ...". Before you
write, decide three things: what makes a window valid, which state lets you check that in O(1), and which
template you need. Longest: shrink while the window is not valid, record after the loop. Shortest: record and
shrink while the window is valid.

It does not apply when growing can both break and repair the condition, as with a sum once negative numbers
are allowed. And when the length of the stretch is given, there is nothing to grow or shrink: slide a window
of fixed size.

Next, in the gym: alg15 is the longest template, and the work is to choose the state. In alg16 the work is to
find the condition that makes a window valid. alg17 is the shortest template, with a state that has to say
"everything I need is in the window".
