+++
id = "intv1"
title = "Intervals: sort by start, then one sweep"
minutes = 45
tier = "core"
requires = ["pyds6"]
leads_to = ["alg50", "alg51"]
summary = "Test two intervals for overlap, and answer questions about many overlapping intervals with one sort and one pass that carries the furthest end so far."
+++

**After this lesson you can** test whether two intervals overlap, answer questions about a whole list of
overlapping intervals with one sort and one pass that carries a single number, the furthest end so far, and
say what one new interval does to a list that is already in order.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A workshop was booked four times in one day. Each booking is written as `[start, end]`, in hours: `[1, 10]`,
`[2, 3]`, `[4, 6]` and `[12, 14]`. Bookings may overlap, because several people can work there at once. For
how many hours was somebody in the workshop?

- [ ] 14 :: That adds up the four lengths: 9 + 1 + 2 + 2. Look at when the bookings `[2, 3]` and `[4, 6]` take place. Somebody was already there during those hours, so they are counted twice.
- [ ] 13 :: That is the time from the first start to the last end: 14 - 1. Check whether anybody was there between 10 and 12.
- [x] 11 :: Right. From 1 to 10 the workshop is in use without a break: 9 hours. The bookings `[2, 3]` and `[4, 6]` lie inside that stretch and add nothing. Then nobody is there until 12, and the last booking adds 2 hours.
- [ ] 9 :: That is the first stretch, from 1 to 10. The booking `[12, 14]` overlaps nothing, and its two hours count as well.
:::

## What an interval is, and when two of them overlap

An **interval** is a stretch between two numbers: a **start** and an **end**, with the start before the end.
In code it is usually a list of two numbers, `[9, 11]`, and a problem hands you a list of such lists. The
numbers are often times, as in this lesson, but they can be anything that lies along a line: kilometres of a
road, line numbers of a file, positions in a string.

One thing has to be settled once: do the two ends belong to the interval? In this lesson an interval is a
stretch of time. Its start is the first moment inside it, and at its end it is over: a booking `[9, 11]`
begins at 9 and has finished at 11. Its length is `end - start`, here 2 hours. Problem statements call such
an interval **half-open**.

When do two intervals `a` and `b` **overlap**, that is, share some time? It is easier to say when they do
not: when one of them is over before the other begins, `a[1] <= b[0]` or `b[1] <= a[0]`. Turn that round and
you have the test to remember: **each of the two starts before the other ends.**

```python
def overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]
```

When they overlap, the time that they share runs from the later of the two starts to the earlier of the two
ends: `[1, 5]` and `[4, 8]` share the hour from 4 to 5.

The special case is two intervals whose ends meet:

```text
hour        9   10  11  12  13
a [9, 11]   |-------|
b [11, 13]          |-------|
```

`a` is over at 11 and `b` begins at 11. They share no time, so they do not overlap: they only **touch**, and
one can follow the other in the same room. But they leave no gap either: the room is in use from 9 to 13
without a break. Both facts are used in this lesson.

Not every problem sees it this way. Some count both ends as part of the interval and call it **closed**.
Then `[9, 11]` and `[11, 13]` share the moment 11, they do overlap, and each `<` in the test becomes `<=`. The
statement decides. Look for the sentence that says what happens when one interval ends exactly where another
starts, and if there is none, ask.

::: predict
An interval `[start, end]` is over at its end, so two intervals that only touch do not overlap. What does
this print?

```python
def overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]

print(overlap([1, 5], [4, 8]), overlap([1, 5], [5, 8]))
print(overlap([1, 9], [3, 4]), overlap([6, 7], [1, 2]))
```

First line: `[1, 5]` and `[4, 8]` share the time from 4 to 5. `[1, 5]` and `[5, 8]` only touch: `1 < 8` is
true, but `5 < 5` is false. Second line: `[3, 4]` lies inside `[1, 9]`, and an interval inside another
overlaps it, because each starts before the other ends. `[6, 7]` and `[1, 2]` are far apart, and the test
does not care which of the two comes first.
:::

## The obvious ways, and what goes wrong

The problem of this lesson: *`bookings` is a list of intervals in no particular order, and they may overlap.
For how long is the workshop in use, that is, how much time is covered by at least one booking?*

- **Add up the lengths.** That gave 14 in the opening question. Time that two bookings share is counted twice.
- **Tick off every hour.** Keep a set of the hours in which somebody is there, add every hour of every
  booking, and count the set. That is correct. But its work grows with the length of the bookings, not with
  their number:

| the same five bookings, written in | calls of `add` on the set |
|---|---|
| hours | 15 |
| seconds | 54 000 |
| milliseconds | 54 000 000 |

And a booking that starts at half past nine cannot be ticked off in hours at all.

Run both versions on five bookings given in seconds. Then change `3600` to `360_000` (hundredths of a second)
and run again: ticking takes about a hundred times as long, and the other function does not notice. The next
section explains how that one works.

```python run
import time

def in_use_by_ticking(bookings):
    busy = set()
    for start, end in bookings:
        for t in range(start, end):         # one entry for every unit of time
            busy.add(t)
    return len(busy)

def time_in_use(bookings):
    xs = sorted(bookings)
    first, far = xs[0]
    total = 0
    for start, end in xs[1:]:
        if start > far:
            total += far - first
            first, far = start, end
        else:
            far = max(far, end)
    return total + (far - first)

hours = [[8, 11], [1, 4], [3, 9], [5, 6], [13, 15]]
unit = 3600                                  # units per hour: seconds
bookings = [[start * unit, end * unit] for start, end in hours]
for f in (in_use_by_ticking, time_in_use):
    begin = time.perf_counter()
    answer = f(bookings)
    print(f"{f.__name__}: {answer} in {(time.perf_counter() - begin) * 1000:.2f} ms")
```

## The idea: sort by start, carry the furthest end

Sort the five bookings by start and draw them one under the other:

```text
hour      1  2  3  4  5  6  7  8  9  10 11 12 13 14 15
[1, 4]    |--------|
[3, 9]          |-----------------|
[5, 6]                |--|
[8, 11]                        |--------|
[13, 15]                                      |-----|
```

Read from top to bottom. Because of the sorting, every booking starts at the same time as the ones above it
or later. So a new booking can be connected to the stretch built so far in one way only: by starting before
that stretch has ended. And where does the stretch end? At the latest end among its bookings, its
**furthest end so far**. That is one number, and it is all that has to be remembered about everything above.

Look at `[8, 11]`. The booking above it, `[5, 6]`, was over long before 8. The stretch was not: `[3, 9]` is
still running, so the furthest end so far is 9, and `[8, 11]` continues the stretch.

Now `[13, 15]`. It starts after the furthest end so far, which is 11 by then, so there is a gap in front of
it. Every booking still to come starts later still, so nothing will ever fill that gap. The stretch from 1 to
11 is finished for good, and a new one begins.

A run of intervals that hang together like this is called a **group** in this lesson, and one pass over the
sorted intervals a **sweep**.

1. **Sort by start.**
2. **Open a group** with the first interval. Carry two numbers: `first`, where the group starts, and `far`,
   its furthest end so far.
3. **Gap or no gap?** Compare the start of the next interval with `far`. If `start <= far` there is no gap:
   **extend** the group with `far = max(far, end)`. If `start > far` there is a gap: **close** the group
   (here: add its length to the total) and open a new one with this interval.
4. **Close the last group** after the loop. No gap comes after it, so the loop never closes it.

```python
def time_in_use(bookings):
    if not bookings:
        return 0
    xs = sorted(bookings)                # 1. sort by start
    first, far = xs[0]                   # 2. open a group
    total = 0
    for start, end in xs[1:]:
        if start > far:                  # 3. a gap: close the group ...
            total += far - first
            first, far = start, end      #    ... and open a new one
        else:
            far = max(far, end)          # 3. no gap: extend the group
    return total + (far - first)         # 4. close the last group
```

Two reminders from the lesson on sorting. `sorted` builds a new list and leaves the caller's list alone. And
it compares lists as it compares tuples, by their first elements and by the second ones only where the first
are equal, so a plain `sorted(bookings)` sorts by start.

The test in step 3 is `start > far`, not `>=`: a booking that starts exactly at `far` only touches the group,
but it leaves no gap, so the stretch goes on.

Here is the sweep on the five bookings of the drawing:

| booking | `far` before | gap? | what happens | `first`, `far` afterwards | `total` |
|---|---|---|---|---|---|
| `[1, 4]` | | | opens the first group | 1, 4 | 0 |
| `[3, 9]` | 4 | no: 3 ≤ 4 | extend | 1, 9 | 0 |
| `[5, 6]` | 9 | no: 5 ≤ 9 | extend: `max(9, 6)` is still 9 | 1, 9 | 0 |
| `[8, 11]` | 9 | no: 8 ≤ 9 | extend | 1, 11 | 0 |
| `[13, 15]` | 11 | yes: 13 > 11 | close: add 11 − 1. Open a new group | 13, 15 | 10 |
| (after the loop) | | | close the last group: add 15 − 13 | | 12 |

Now step through it on six other bookings. They are drawn as bars, first in the order in which they were
given and then sorted, and the bar that the sweep is looking at is marked with `i`.

::: trace intervals=xs
Watch `far`: it is the right-hand edge of the group, and each new bar is compared with it and with nothing
else.

```python
xs = [[6, 9], [1, 3], [12, 14], [2, 7], [4, 5], [14, 17]]
xs.sort()
first, far = xs[0]
total = 0
for i in range(1, len(xs)):
    start, end = xs[i]
    if start > far:
        total += far - first  #? total
        first, far = start, end
    else:
        far = max(far, end)  #? far
total += far - first
print(total)
```

The bar `[4, 5]` changed nothing: it lies inside the group, and `far` stayed at 7. Because `far` stayed at 7,
the next bar, `[6, 9]`, still belonged to the group, although the bar before it had ended at 5. And `[14, 17]`
starts exactly where `[12, 14]` ends: no gap, so the second group ran on to 17.
:::

Now do the grouping yourself.

::: hand show=xs intervals=xs
The eight bars are the bookings of one room, sorted by start: bar 0 starts first. Split them into groups. A
bar starts a new group when it starts after every bar above it has ended, so that the room is empty for a
while before it. A bar that starts at the very moment at which the last of the bars above it ends leaves no
gap and belongs to their group. Go from top to bottom and click every bar that starts a new group, beginning
with bar 0, which starts the first one. Press Done when the first bar of every group has been clicked.

```python
xs = [[1, 2], [4, 9], [5, 6], [7, 8], [9, 11], [13, 14], [16, 20], [17, 18]]
opened = []
far = xs[0][1]
opened.append(0)  #! pick xs[0]
for i in range(1, len(xs)):
    if xs[i][0] > far:
        opened.append(i)  #! pick xs[i]
    far = max(far, xs[i][1])
```

Four groups. Bar 3, `[7, 8]`, starts after the bar above it has ended, and still it opens no group: bar 1
runs until 9. Bar 4 starts at 9, exactly where the group ends, and continues it. For every bar you needed one
number, the furthest end of the bars above it.
:::

## The classic bug: the last end is not the furthest end

`far = max(far, end)` can look fussy. The newest interval starts last, so does it not also end last? No. The
intervals are sorted by start, and that says nothing about their ends: a short interval inside a long one
starts later and ends earlier.

::: predict
This sweep should return the total time that is covered by at least one interval. It says `far = end` where
the correct version says `far = max(far, end)`. What does it print?

```python
def time_in_use(bookings):
    xs = sorted(bookings)
    first, far = xs[0]
    total = 0
    for start, end in xs[1:]:
        if start > far:
            total += far - first
            first, far = start, end
        else:
            far = end
    return total + (far - first)

print(time_in_use([[1, 10], [2, 3], [4, 6]]))
```

The correct answer is 9: `[1, 10]` covers the other two. This version forgets that. After `[2, 3]` it sets
`far` to 3, so `[4, 6]` seems to start after a gap: it closes a group of length 3 − 1 = 2, opens a new one, and
returns 2 + 2 = 4. Comparing with the end of the interval before, in place of the furthest end so far, is the
most common mistake in interval code, and it only shows on an input in which one interval lies inside another.
Put such an input into your own tests.
:::

## What it costs

- **Time:** O(n log n) for the sort, then O(n) for the sweep, which looks at every interval once. The sort
  dominates: **O(n log n)**. If the intervals arrive sorted by start, the sweep alone is O(n).
- **Space:** O(n) for the sorted copy. The sweep itself carries two numbers.

Nothing depends on how long the intervals are, or on whether they are written in hours or in milliseconds.

::: quiz
This function counts the stretches during which a room is in use without a break. A colleague changes
`start > far` to `start >= far`. For which bookings does the function now return a different number?

```python
def busy_stretches(bookings):
    count = 0
    far = None
    for start, end in sorted(bookings):
        if far is None or start > far:
            count += 1
            far = end
        else:
            far = max(far, end)
    return count
```

- [ ] `[[1, 5], [3, 8]]` :: 3 is neither greater than 5 nor equal to it, so both versions extend the stretch and return 1.
- [ ] `[[1, 5], [6, 8]]` :: 6 is greater than 5, so both versions see a gap and return 2.
- [x] `[[1, 5], [5, 8]]` :: Right. The second booking starts exactly where the first one ends. `5 > 5` is false, so the original counts one stretch from 1 to 8. `5 >= 5` is true, so the changed version counts two. One character decides what touching intervals do, and which is right depends on the statement.
- [ ] None of these: `>` and `>=` differ only when two bookings start at the same time :: The test compares a start with `far`, which is an end. Look for the list in which a start is equal to the end before it.
:::

## A tidy list and one newcomer: three parts

What a sweep leaves behind is tidy: groups that are sorted by start, with a gap between any two of them. Many
problems start from such a list: the opening hours of a shop, the free slots of a calendar. Then **one new
interval** arrives, and the question is what it does to the list.

No sort is needed, and no furthest end. In a tidy list the ends are in order as well as the starts, so the
newcomer cuts the list into three parts:

```text
hour      8  9  10 11 12 13 14 15 16 17 18 19 20 21 22 23
hours     |-----|  |-----|  |--------|  |-----|  |-----|
closed                |--------------------|
          before   <-- overlap the newcomer -->  after
```

1. **Entirely before:** the intervals that are over when the newcomer begins, `end <= new_start`. They come
   first in the list.
2. **Overlapping the newcomer:** a run of neighbours in the middle. It may be empty.
3. **Entirely after:** the intervals that begin when the newcomer is over, `start >= new_end`. They come
   last.

A worked example. *The opening hours of a shop are a tidy list. On one day the shop has to close for a while:
`closed` is one interval. Return the opening hours of that day.* The parts before and after are kept as they
are. An interval of the middle part loses what the closure covers, and whatever sticks out on the left or on
the right is kept.

```python
def cut_out(hours, closed):
    out = []
    for start, end in hours:
        if end <= closed[0] or start >= closed[1]:    # entirely before, or entirely after: keep it
            out.append([start, end])
        else:                                         # overlaps the closure: keep what sticks out
            if start < closed[0]:
                out.append([start, closed[0]])        # the piece on the left
            if end > closed[1]:
                out.append([closed[1], end])          # the piece on the right
    return out
```

On the drawing, `cut_out(hours, [12, 19])` returns `[[8, 10], [11, 12], [19, 20], [21, 23]]`: `[11, 13]`
keeps its first hour, `[14, 17]` disappears, and `[18, 20]` keeps its last hour. It is one pass, O(n), and
because the three parts come in order, the result is tidy again without any sorting.

::: quiz
A list holds 1000 intervals. It is sorted by start, and there is a gap between any two neighbours. One new
interval overlaps the intervals at positions 412 and 430 of the list. What do you know about the intervals at
positions 413 to 429?

- [ ] Nothing yet: each of them has to be tested against the new interval :: The list is in order. The interval at 413 starts after the one at 412 has ended, and the one at 429 is over before the one at 430 begins. Where does that put them relative to the new interval, which reaches from inside 412 to inside 430?
- [x] Every one of them lies entirely inside the new interval :: Right. The new interval is still running when 412 ends, and it has not ended when 430 starts. Everything between those two moments is covered by it. The intervals that a newcomer overlaps are always a run of neighbours.
- [ ] None of them overlaps it: a new interval can overlap at most two, one at each of its ends :: It can stick out into two at most, one at each end. Any number of short intervals can lie inside it as well.
- [ ] They overlap it only if they are longer than the gaps between them :: Their lengths do not matter. What matters is where they lie: after the end of 412 and before the start of 430.
:::

::: note Coming from Java or C++
Python needs no comparator here: `sorted(intervals)` orders lists of two numbers by start. In Java you would
write `Arrays.sort(a, (x, y) -> Integer.compare(x[0], y[0]))`. `first, far = xs[0]` and
`for start, end in xs` unpack a pair into two names in one step. And remember that `xs.sort()` rearranges the
caller's list, as `Arrays.sort` does: use `sorted` unless the statement allows you to change the input.
:::

## Your turn

::: arrange
`taken` is a tidy list of bookings, and `new` is a booking somebody asks for. Build the function that says
whether `new` is free of clashes. It walks through the three parts: it passes over the bookings that lie
entirely before `new`, and it stops at the first one that lies entirely after.

```python
def is_free(taken, new):
    for start, end in taken:
        if start >= new[1]:
            break
        if end > new[0]:
            return False
    return True

taken = [[8, 10], [12, 14], [15, 18]]
print(is_free(taken, [10, 12]), is_free(taken, [9, 11]), is_free(taken, [18, 20]))
```
:::

::: exercise lintv01 complete
The sweep again, with another question for the groups: not their total length, but the longest one. The sort
and the loop are written for you. Fill in step 3 and step 4.
:::

::: exercise lintv02 write
Now the whole sweep on your own. This time the answer lies between the groups. Decide first which numbers
have to be carried, and what the carried end should be before the first booking.
:::

::: explain
A sweep adds up the time that a list of intervals covers. It compares the start of each interval with `far`,
the furthest end so far, and closes the current group for good as soon as an interval starts after `far`. Why
does that only work when the intervals are sorted by start? Give a short unsorted list on which the same pass
returns a wrong total.
---
After sorting, every interval still to come starts no earlier than the current one. So when one interval
starts after `far`, all later ones do too, nothing can reach back into the gap, and the group really is
finished. Without the sort a later interval may start much earlier. On `[[1, 2], [5, 6], [0, 9]]` the pass
closes the group `[1, 2]`, then meets `[0, 9]`, which covers both earlier intervals and the gap between them:
it returns 1 + 4 = 5 where 9 is right.
:::

## How to recognise it

Think "sort by start and sweep" when a problem gives you intervals in no particular order and asks about what
they cover together: the words "overlap", "merge", "union", "covered", "busy", "free" or "gap" are the
signals, and so is any list of pairs that stand for a start and an end. Say the plan like this: "I sort by
start, which is O(n log n), and then one pass carries the furthest end so far."

When the list is already sorted and free of overlaps and a single interval is added, removed or looked up, do
not sort again: think of the three parts, before, overlapping and after, and one pass in O(n).

The sweep does not answer "how many intervals are open at the same moment?". The furthest end so far knows
that a group goes on, not how many intervals are running inside it. That needs a count, and it is the next
lesson.

Next, use it under the clock in the gym: alg50 (Merge Intervals) asks for the groups themselves, as a list of
intervals, and alg51 (Insert an Interval) puts a newcomer into a tidy list. Read in both statements what they
say about intervals that touch.
