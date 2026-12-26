+++
id = "greedy1"
title = "Greedy: one pass, one number carried along"
minutes = 45
tier = "core"
requires = ["cost1", "pyds6"]
leads_to = ["alg76", "alg77", "alg83"]
summary = "Solve a problem in one pass that carries a single number, and argue why its choices are safe, or show with a small example that they are not."
+++

**After this lesson you can** recognise a problem that one pass can solve by carrying a single number, name
that number, and give the argument that the pass is right, or the small example that shows it is wrong.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
A cashier pays out an amount in coins and always takes the largest coin that still fits. The function returns
the number of coins used. Work out what this prints: the count for 8, then the count for 6.

```python
def largest_first(amount, coins):
    used = 0
    for coin in sorted(coins, reverse=True):
        while amount >= coin:
            amount -= coin
            used += 1
    return used

print(largest_first(8, [1, 3, 4]), largest_first(6, [1, 3, 4]))
```

For 8 the cashier takes 4 and 4: two coins, and nothing pays 8 with fewer. For 6 the cashier takes 4, and
after it only 1 and 1 fit: three coins. But 3 + 3 pays 6 with two. The program does what it was told. The rule
it was told is wrong for these coins.
:::

## A greedy algorithm never takes a choice back

An algorithm is called **greedy** when it builds its answer one choice at a time, takes at every step the
choice that looks best at that moment, and never takes a choice back. The cashier is greedy: the largest coin
looks best, because it leaves the least to pay.

Greedy algorithms are short and fast, because they deal with each item once. The price is that they can be
wrong. With the coins 1, 3 and 4, the first choice for 6 is the 4, and after it only 1 + 1 can follow. The
better answer starts with a coin that looked worse. A method that is right for every set of coins has to
compare the choices, and it does so with a table that holds the best answer for every smaller amount. That is
the subject of the module on dynamic programming.

So a greedy algorithm needs an argument before you may trust it. The usual one is the **exchange argument**:
*take any best answer. If it does not contain my greedy choice, swap my choice into it, and show that the
result is still a valid answer and no worse.* When that swap always works, some best answer contains the
greedy choice, so making the choice loses nothing. The same argument then covers the next choice, and the
one after it.

Try it on the coins. A best answer for 6 is 3 + 3. Swap the greedy choice, the 4, in for one of the coins:
4 + 3 pays 7, which is not a payment of 6 any more. The swap cannot be made, so the argument fails. The
opening question showed that the algorithm fails as well.

## A greedy choice that is right: the meeting that ends first

*A room takes one meeting at a time. Each request is a pair `[start, end]`. A meeting may start at the moment
another one ends. Accept as many requests as possible.*

Several rules look sensible here. Pick one before you read on.

::: quiz
A room takes one meeting at a time. A greedy scheduler repeats one rule: among the meetings that do not
overlap the ones already taken, take the one that ... Which ending of the rule gives the largest possible
number of meetings for every list of requests?

- [ ] ... starts first :: Try the requests [0, 10], [1, 2] and [3, 4]. The one that starts first fills the whole day and blocks two meetings that would both have fitted.
- [ ] ... is shortest :: Try [0, 5], [4, 7] and [6, 11]. The shortest one sits across the other two: taking it gives one meeting where two fit.
- [x] ... ends first :: Right. It frees the room as early as any choice can, and the exchange argument works: in any best schedule the earliest meeting can be replaced by this one without a clash.
:::

The meeting that starts first may run all day, and the shortest one may sit across two others. The rule that
works is **take the meeting that ends first**, because it leaves the room free for the longest time
afterwards. As a pass, with "sort first, then one pass" from the lesson on sorting and binary search:

1. **Sort by end.**
2. **Carry one number**, `free_from`: the time from which the room is free again.
3. **Take or skip.** A meeting that starts at `free_from` or later is taken, and `free_from` moves to its
   end. Any other meeting clashes with the last one taken and is skipped for good.

On six requests, already sorted by end:

| meeting | `free_from` before | decision | `free_from` afterwards |
|---|---|---|---|
| [1, 4] | 0 | take | 4 |
| [3, 5] | 4 | skip, it starts before 4 | 4 |
| [0, 6] | 4 | skip | 4 |
| [5, 7] | 4 | take | 7 |
| [6, 9] | 7 | skip | 7 |
| [8, 10] | 7 | take | 10 |

**The exchange argument.** Call the meeting that ends first E. Take any best schedule, and call its earliest
meeting M. E ends no later than M, because E ends first of all. Every other meeting of the schedule starts
when M has ended or later, so it also starts when E has ended or later. Put E in the place of M: nothing
clashes, and the schedule has as many meetings as before. So some best schedule contains E, and taking E
loses nothing. What is left is the same problem for the meetings that start after E ends.

Now make the choices yourself.

::: hand show=xs,taken intervals=xs,taken
Fill one room with as many of these meetings as possible. Each bar is a meeting from its start to its end.
Use the greedy rule: again and again, click the meeting that **ends first** among those that do not overlap a
meeting you have already taken. The list `taken` shows the meetings you have. Press Done when none of the
meetings that are left fits.

```python
xs = [[4, 9], [0, 3], [8, 10], [2, 5], [1, 14], [5, 7], [11, 13], [9, 12]]
taken = []
free_from = 0
for i in sorted(range(len(xs)), key=lambda k: xs[k][1]):
    if xs[i][0] >= free_from:
        taken.append([xs[i][0], xs[i][1]])  #! pick xs[i]
        free_from = xs[i][1]
```

Four meetings fit. The long meeting from 1 to 14 starts second of all and was never taken: taking it would
have blocked everything else. You never had to compare two whole schedules. Each click needed one number, the
end of the meeting you took last.
:::

## Three shapes of a one-pass greedy

Most greedy solutions in interviews do not even sort. They are one pass over the input with **one number that
is carried from item to item**, like `free_from` above. Writing the loop is easy. The work is to find the
number and to say why it is enough. Three shapes cover most cases.

### Shape 1: a summary of everything on one side

*A gauge records the level of a river once a day, for at least one day. Return the first day on which the
gap between the highest and the lowest level so far, that day included, is at least `d`. Return `None` if
there is no such day.*

The slow way works out, for every day, the highest and the lowest of all the days up to it. Each of those is
a scan of up to n values, so the whole thing is O(n²).

But the question on a day needs only two facts about all the days before it: their highest level and their
lowest. Both can be brought up to date with one comparison when a new day arrives. So the pass carries a
**summary** of the past, two numbers here, and never looks back:

```python
def first_wide_day(levels, d):
    lowest = levels[0]
    highest = levels[0]
    for day, x in enumerate(levels):
        lowest = min(lowest, x)            # 1. bring the summary up to date
        highest = max(highest, x)
        if highest - lowest >= d:          # 2. answer from the summary alone
            return day
    return None
```

On `[5, 6, 4, 6, 9, 3]` with `d = 4`:

| day | level | `lowest` | `highest` | gap |
|---|---|---|---|---|
| 0 | 5 | 5 | 5 | 0 |
| 1 | 6 | 5 | 6 | 1 |
| 2 | 4 | 4 | 6 | 2 |
| 3 | 6 | 4 | 6 | 2 |
| 4 | 9 | 4 | 9 | 5: return 4 |

**Why it is enough.** The earlier days matter to the question only through their highest and their lowest
level. Two rivers with different pasts and the same two numbers get the same answers from here on, so nothing
else about the past is worth keeping.

A summary describes one side of the current item, here the left. When the question at each item is about the
items after it, walk from the right end, so that the summary of that side is ready when you get to the item.

::: quiz
An app receives the lap times of a runner one at a time and has no room to store them all. After each lap it
must say whether that lap was slower than the average of all the laps before it. What is the least it has to
carry from one lap to the next?

- [ ] The slowest and the fastest lap so far :: The average lies somewhere between those two, and where it lies depends on all the other laps. The question is about the average, so ask what an average is made of.
- [ ] Every earlier lap time, in a list that grows with each lap :: That answers the question, but it is not the least, and the app has no room for it. The earlier laps matter only through two numbers.
- [ ] The time of the previous lap, and of the lap before it :: Two laps say nothing about the laps before them. A very slow first lap still counts in the average ten laps later.
- [x] The sum of the earlier lap times, and their number :: Right. The average is the sum divided by the number of laps, and both are brought up to date in one step per lap. A summary need not be a minimum or a maximum: it is whatever the question depends on.
:::

### Shape 2: extend or restart

Here the pass carries a **candidate**: a start position that may still turn out to be the answer, with one
number that says how the candidate is doing. Each item either extends the candidate or kills it. When the
candidate dies, the pass does not go back to try the next start. It restarts behind the place where the
candidate died, and the interesting part is why that is allowed.

*An electric van drives down a coast road past n charging points to a ferry. At point i it can take on
`charge[i]` units. The stretch from point i to the next point (from the last point: to the ferry) uses
`use[i]` units. A tow truck sets the van down, with an empty battery, at a point of your choice. The battery
is large enough to hold any amount. Return the first point from which the van gets to the ferry, or `None` if
there is none.*

The slow way tries every point with a drive of its own: O(n²). The pass has three steps.

1. **Extend.** The candidate drives the next stretch: add what the point gives, take off what the stretch
   uses.
2. **Test.** A battery below zero means that the candidate ran dry on this stretch.
3. **Restart.** The next point becomes the candidate, with an empty battery.

```python
def first_good_start(charge, use):
    start = 0                              # the candidate
    battery = 0                            # what the candidate has left
    for i in range(len(charge)):
        battery += charge[i] - use[i]      # 1. extend
        if battery < 0:                    # 2. test
            start = i + 1                  # 3. restart behind the stretch that failed
            battery = 0
    return start if start < len(charge) else None
```

On `charge = [3, 1, 2, 5, 1, 2]` and `use = [2, 4, 1, 3, 2, 2]`:

| `i` | `charge[i] - use[i]` | `battery` | `start` afterwards |
|---|---|---|---|
| 0 | +1 | 1 | 0 |
| 1 | -3 | -2: ran dry, back to 0 | 2 |
| 2 | +1 | 1 | 2 |
| 3 | +2 | 3 | 2 |
| 4 | -1 | 2 | 2 |
| 5 | 0 | 2 | 2 |

**Why may the pass skip the points in between?** Suppose the candidate `start` runs dry on stretch j, and
take any point t between `start` and j. The van from `start` got to t with 0 or more in its battery, or it
would have run dry before. A van that is set down at t has exactly 0 there. From t on, both vans take on and
use the same amounts, so the van from t never has more than the other one. The other one runs dry on stretch
j, so the van from t runs dry there or earlier. Not one of the points from `start` to j can be the answer.
They are all thrown away in one step, and the first point that is still possible is j + 1.

Step through it on another road. The shaded cells are the stretch that the candidate has driven.

::: trace span=charge[start..i]
Watch `start`. It only ever jumps forward, past the stretch on which the battery went below zero.

```python
charge = [2, 1, 4, 1, 3, 2]
use = [1, 3, 2, 4, 1, 3]
start = 0
battery = 0
for i in range(len(charge)):
    battery += charge[i] - use[i]  #? battery
    if battery < 0:
        start = i + 1  #? start
        battery = 0
print(start)
```

Two candidates died, at stretches 1 and 3. The points 1 and 3 were never tried as starts of their own, and
did not have to be. Every point was read once.
:::

::: quiz
This function looks for the first position from which the running total never drops below zero, all the way
to the end of the list. When the total drops below zero at index `i`, it restarts at `i + 1` and never tries
the positions between the old `start` and `i`. Why is that safe?

```python
def first_safe_start(gain):
    start = 0
    spare = 0
    for i, g in enumerate(gain):
        spare += g
        if spare < 0:
            start = i + 1
            spare = 0
    return start
```

- [ ] Those positions were candidates earlier in the pass and have failed already :: Only one position is the candidate at any time. The positions in between were never tried on their own, so something else has to rule them out.
- [x] A fresh start there has no more than the old candidate had, so it fails by `i` too :: Right. The old candidate arrived at each of those positions with 0 or more, and a fresh start has exactly 0 there. With no more to begin with, it cannot get further.
- [ ] A later start is always better, because it has fewer items to get through :: A later start also gives up whatever the earlier items would have added. That is the reason the positions in between fail, not a reason to prefer them.
- [ ] It is not safe: the function is right only for lists in which the total drops below zero once :: Try `[1, -2, 1, -2, 3]`, which drops twice. The function returns 4, and 4 is the only position from which the total stays at 0 or more.
:::

### Shape 3: the furthest reach

The carried number is a position: how far the piece you are in has to extend. Any item may push it further
out. When the pass arrives at that position and nothing has pushed it on, the piece is complete.

*A textbook has n chapters, numbered from 0. Some chapters point forward ("see chapter 5"). `far[i]` is the
last chapter that chapter i points to, or i itself if it points to no later chapter. The book is to be bound
in as many volumes as possible. A volume is a run of consecutive chapters, and no chapter may point into a
later volume. Return the number of the last chapter of each volume.*

1. **Push the reach.** The current volume must go at least as far as anything in it points:
   `reach = max(reach, far[i])`.
2. **Cut when you arrive.** If `i == reach`, no chapter so far points past chapter i, and the volume ends
   here.

```python
def volume_ends(far):
    ends = []
    reach = 0                              # the current volume must go at least this far
    for i in range(len(far)):
        reach = max(reach, far[i])         # 1. push the reach
        if i == reach:                     # 2. cut when you arrive
            ends.append(i)
    return ends
```

On `far = [2, 1, 2, 3, 6, 5, 6, 7]` the pass returns `[2, 3, 6, 7]`: chapter 0 points to chapter 2, so the
first volume cannot end before it. Chapter 3 points nowhere and is a volume of its own. Chapter 4 points to
chapter 6, and chapter 7 is alone again.

**Why is it right to cut at the first chance?** A cut after chapter i is allowed exactly when no chapter up
to i points past i. That depends on the chapters and not on where the earlier cuts were made, so a cut never
spoils a later one, and the most volumes come from cutting wherever a cut is allowed. One number is enough
because, of all the pointers seen so far, only the one that goes furthest can still forbid a cut.

In this problem the reach says how far a piece **must** go. In other problems it says how far you **can**
get. The number is updated in the same way.

::: trace span=far[i..reach]
The shaded cells are the part of the current volume that is still ahead: from `i` to `reach`. A volume ends
when the shaded part has shrunk to the cell under `i`.

```python
far = [1, 3, 2, 3, 4, 7, 6, 7]
ends = []
reach = 0
for i in range(len(far)):
    reach = max(reach, far[i])  #? reach
    if i == reach:
        ends.append(i)  #? ends
print(ends)
```

When the pass came to chapter 1 the reach was 1, but chapter 1 itself pushed it to 3 before the test, so no
volume ended there. Chapter 2 points only to itself and still could not end a volume: the reach remembered
chapter 1.
:::

::: predict
`far[i]` is the furthest position that position `i` is tied to. What does this print?

```python
def cuts(far):
    ends = []
    reach = 0
    for i in range(len(far)):
        reach = max(reach, far[i])
        if i == reach:
            ends.append(i)
    return ends

print(cuts([0, 3, 2, 3, 5, 5]))
```

Position 0 is tied to nothing later, so the first piece ends at once. Position 1 pushes the reach to 3.
Position 2 is tied only to itself, but the reach is still 3, so there is no cut at 2. The pass arrives at 3
with the reach unchanged and cuts. Position 4 pushes the reach to 5, where the last piece ends. If you
answered `[0, 2, 3, 5]`, you let position 2 decide alone and forgot what position 1 had asked for.
:::

## What it costs

Each of these passes reads every item once and does a fixed amount of work for it: **O(n) time**. Each
carries one or two numbers: **O(1) extra memory**. The list of answers that a pass builds is its output and
is not counted. The slow versions compare everything with everything: for every day all the earlier days, for
every start a drive of its own, for every cut all the chapters before it. That is O(n²). The meetings need a
sort first, so they cost O(n log n): the sort dominates.

Run both versions of the van problem. On this road every van gets as far as the last stretch and runs dry
there, which is the worst case for the slow version. Then change `2000` to `4000` and run again: the slow one
takes about four times as long, the fast one about twice.

```python run
import time

def first_good_start_slow(charge, use):
    n = len(charge)
    for start in range(n):                     # a drive of its own for every point
        battery = 0
        i = start
        while i < n and battery >= 0:
            battery += charge[i] - use[i]
            i += 1
        if battery >= 0:
            return start
    return None

def first_good_start(charge, use):
    start = 0
    battery = 0
    for i in range(len(charge)):
        battery += charge[i] - use[i]
        if battery < 0:
            start = i + 1
            battery = 0
    return start if start < len(charge) else None

n = 2000
charge = [1] * n
use = [1] * (n - 1) + [2]                      # only the last stretch costs more than a point gives
for f in (first_good_start_slow, first_good_start):
    begin = time.perf_counter()
    answer = f(charge, use)
    print(f"{f.__name__}: {answer} in {(time.perf_counter() - begin) * 1000:.2f} ms")
```

In an interview, say the number and the reason together: "I carry the furthest reach. It is enough because
only the pointer that goes furthest can forbid a cut. One pass, O(n) time, O(1) extra space."

## Your turn

::: arrange
Build the function that counts the most meetings that fit into one room. It is the pass you did by hand: sort
by end, carry `free_from`, take or skip. Times are 0 or later.

```python
def most_meetings(meetings):
    taken = 0
    free_from = 0
    for start, end in sorted(meetings, key=lambda m: m[1]):
        if start >= free_from:
            taken += 1
            free_from = end
    return taken

print(most_meetings([[1, 10], [2, 3], [4, 5], [5, 8]]))
```
:::

::: exercise lgreedy01 complete
Extend or restart, on a ring road: after the last station the drive goes on to the first one. The loop is
given. Fill in the restart, and decide at the end what the pass has to know about the whole ring.
:::

::: exercise lgreedy02 write
The furthest reach on your own. This time nobody hands you the reach of each position: decide first what a
letter forces, and how to know it when you stand at the letter.
:::

::: explain
With the coins 1, 3 and 4, "always take the largest coin that fits" pays 6 with three coins although two are
enough. With meetings, "always take the one that ends first" gives the most meetings every time. What does the
exchange argument show for the meetings, and at which step does it break for the coins?
---
For the meetings it shows that the greedy choice is part of some best answer: in any best schedule the
earliest meeting can be replaced by the one that ends first of all, because that one ends no later, so nothing
clashes and the count stays the same. For the coins the swap is not possible: the best answer for 6 is 3 + 3,
and putting the 4 in the place of a 3 changes the amount to 7, which is no longer a valid answer. A greedy
choice may be trusted only when swapping it into a best answer keeps the answer valid and no worse.
:::

## How to recognise it

Think of a greedy pass when the input is long, the statement asks for "the first", "the most", "the fewest"
or "as many as possible", and an O(n) or O(n log n) solution is expected. Then look for the number. Ask what
the rest of the pass has to know about everything behind it:

- only the best value of one side: a running summary;
- a start that, once it fails, takes every start inside it down with it: extend or restart;
- pieces that must not be cut in the wrong place: the furthest reach.

Then try to break your rule with a small input, as the amount 6 breaks "largest coin first". If you find one,
the problem is not greedy: a choice made now changes what is possible later in a way that no single number
holds, and the choices have to be compared in a table. If you cannot break it, give the argument: say why the
number is enough, or exchange your choice into a best answer.

Next, in the gym: alg83 (Buildings With an Ocean View) needs a summary of one side, and the work is to pick
the side and the summary. alg76 (Maximum Subarray) keeps a candidate stretch going and has to decide when a
fresh start is better. alg77 (Jump Game) carries a reach.
