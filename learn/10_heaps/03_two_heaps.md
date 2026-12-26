+++
id = "heap3"
title = "Two heaps facing each other"
minutes = 40
tier = "core"
requires = ["heap1", "heap2"]
leads_to = ["alg49"]
summary = "Keep a growing collection split into a lower and an upper group, with the border between them always in reach."
+++

**After this lesson you can** keep a stream of values split into a lower and an upper group with two heaps, so
that the border between the groups can be read at any moment and each new value costs O(log n).

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
In a competition the best quarter of the entries win a prize: with n entries, that is `n // 4` prizes. After
every entry this program notes the lowest score that wins a prize, or `None` while there is no prize. Work out
what it prints: the notes after the 4th, 5th, 6th, 7th and 8th entry.

```python
seen = []
notes = []
for x in [50, 20, 70, 40, 90, 60, 80, 30]:
    seen.append(x)
    seen.sort()
    prizes = len(seen) // 4
    notes.append(seen[-prizes] if prizes else None)
print(notes[3:])
```

There is one prize from the 4th entry on and a second one from the 8th. The 70 is the best of the first four.
The 90 takes the prize from it, and 60 and 80 change nothing. Then the 30 arrives. It wins nothing, but it is
the 8th entry, so there is a second prize now, and it goes to the 80. The output is `[70, 90, 90, 90, 80]`. If
you ended with 90, you noticed that 30 is a low score and forgot that the number of prizes grows.
:::

## Only the border matters

The program is correct. After every entry it puts the whole list in order again and then reads one number from
it. For n entries that is n sorts, and even a sort of a list that is almost in order has to look at every item:
at least n steps per entry, and about n² in total.

Think about what one report needs. The scores fall into two groups: the **upper group**, which wins the prizes,
and the **lower group**, everything else. The report is the lowest score of the upper group. When a new entry
arrives, at most one score changes sides, and it is always one of two: the lowest of the upper group or the
highest of the lower group. How the other scores are ordered inside their groups is of no interest to anybody.

```text
      lower group (no prize)                    upper group (prizes)

      20  30  40  50  60  70                      80  90
                          ^^                      ^^
              highest of the lower group      lowest of the upper group
                            \____ the border ____/
```

"The smallest of a group, again and again, while the group changes" is the job of a heap. The upper group needs
its smallest item on top: a min-heap. The lower group needs its **largest** item on top: a max-heap. The two
tops face each other across the border.

Could the lower group be thrown away? The lesson "Heap techniques: the best k, and the next of many" kept the k
best scores of a stream in one heap and forgot all the others at once.

::: quiz
After every score a program reports the lowest score among the best quarter, which is the best `n // 4` of the n
scores so far. To save memory, it keeps only the scores of the best quarter in a min-heap and forgets every
other score at once. What is wrong with that?

- [ ] Nothing: a score that is not among the best quarter now can never be among it later, because scores only arrive :: That argument holds when the number of places is fixed. What happens to `n // 4` while low scores go on arriving?
- [ ] The heap has the wrong item on top: for the best scores the largest has to be on top :: The report is the lowest of the best scores, and that is what a min-heap has on top. Look at the scores that are no longer in memory.
- [x] When `n // 4` grows by one, the new place belongs to the best of the scores that were forgotten :: Right. After 50, 20, 70, 40, 90, 60, 80, 30 the second place goes to the 80, which had been turned away one step earlier. With a fixed number of places it could never have come back.
---
So the choice between one heap and two depends on the size rule. A fixed number of places: one heap of k items,
and the rest may go. A number of places that grows: keep the rest as well, in a heap of its own.
:::

## Two heaps, two rules, three steps

`rest` holds the lower group and `prize` the upper group. Two rules have to be true after every entry. Rules of
this kind are called **invariants**: whatever a step breaks, the same round has to repair.

- **The order rule:** every score in `rest` is less than or equal to every score in `prize`.
- **The size rule:** `prize` holds exactly `n // 4` scores. (This is the rule of this problem. Other problems
  have others.)

For each new score:

1. **Enter on the right side.** Compare the score with the border. If it is higher than the lowest score in
   `prize`, it goes into `prize`, otherwise into `rest`. The order rule holds again.
2. **Repair the size.** One entry changes both sizes by one at most, so at most one item has to cross. If
   `prize` is one short, the highest of `rest` crosses. If `prize` has one too many, the lowest of `prize`
   crosses. Taking the item at the border is what keeps the order rule true.
3. **Read the border.**

Here are the eight scores of the opening question and one more. The groups are written in order to make them
easy to read. A heap does not keep them in order, it only keeps the item at the border on top.

| `x` | enters | then crosses | `rest` | `prize` | report |
|---|---|---|---|---|---|
| 50, 20, 70 | `rest` | nothing: no prize yet | 20 50 70 | | None |
| 40 | `rest` | 70 goes up: `prize` was one short | 20 40 50 | 70 | 70 |
| 90 | `prize` | 70 goes down: `prize` had one too many | 20 40 50 70 | 90 | 90 |
| 60 | `rest` | nothing | 20 40 50 60 70 | 90 | 90 |
| 80 | `rest` | nothing | 20 40 50 60 70 80 | 90 | 90 |
| 30 | `rest` | 80 goes up: `prize` was one short | 20 30 40 50 60 70 | 80 90 | 80 |
| 75 | `rest` | nothing | 20 30 40 50 60 70 75 | 80 90 | 80 |

### The minus signs

A reminder: `heapq` always puts the smallest item on top. For a max-heap you store every value negated, so that
the largest value becomes the smallest number. Here only `rest` is a max-heap. So a score is negated when it
goes into `rest` and negated again when it comes out, and `prize` holds plain scores.

```python
import heapq

def report_cutoffs(scores):
    rest = []                       # the lower group: NEGATED, so -rest[0] is its highest score
    prize = []                      # the upper group: prize[0] is its lowest score
    n = 0
    reports = []
    for x in scores:
        n += 1
        if prize and x > prize[0]:                         # 1. enter on the right side
            heapq.heappush(prize, x)
        else:
            heapq.heappush(rest, -x)
        if len(prize) < n // 4:                            # 2. repair the size
            heapq.heappush(prize, -heapq.heappop(rest))    #    the highest of rest goes up
        elif len(prize) > n // 4:
            heapq.heappush(rest, -heapq.heappop(prize))    #    the lowest of prize goes down
        reports.append(prize[0] if prize else None)        # 3. read the border
    return reports
```

While `prize` is empty there is no border to compare with. The new score goes into `rest`, and step 2 then lifts
the highest score of all, whichever it is.

Step through it. Three scores have arrived before the program starts, and five more follow. The two lists are
the heaps as Python keeps them, so `rest` shows negative numbers, and only the first cell of each list is in a
known place.

::: trace
The border lies between the first cell of `rest` (read it without its minus sign) and the first cell of `prize`.
Each time an item is about to cross, say which score will be on top of `prize` afterwards.

```python
import heapq

rest = [-60, -45, -50]
prize = []
n = 3
reports = []
for x in [65, 80, 40, 90, 75]:
    n += 1
    if prize and x > prize[0]:
        heapq.heappush(prize, x)
    else:
        heapq.heappush(rest, -x)
    if len(prize) < n // 4:
        heapq.heappush(prize, -heapq.heappop(rest))  #? prize[0]
    elif len(prize) > n // 4:
        heapq.heappush(rest, -heapq.heappop(prize))  #? prize[0]
    reports.append(prize[0])
print(reports)
```

The 80 won the prize, lost it to the 90 and got the second prize one step later, when the 75 made the number of
entries 8. It crossed the border twice, and nobody ever searched for it: each time it was on top of its heap.
:::

::: predict
`low` is a max-heap (its values are stored negated) and `high` is a min-heap. Together they hold 3, 4, 5, 7 and
9. The size rule of this program is that `high` holds exactly two values. A new value, 8, arrives. What does the
program print?

```python
import heapq

low = [-5, -3, -4]
high = [7, 9]
x = 8
if x > high[0]:
    heapq.heappush(high, x)
else:
    heapq.heappush(low, -x)
if len(high) > 2:
    heapq.heappush(low, -heapq.heappop(high))
print(-low[0], high[0])
```

The 8 is larger than the 7 on top of `high`, so it enters there. Now `high` holds 7, 8 and 9, one too many, and
the value at the border crosses: that is the 7, not the 8 that came last. It becomes the largest value of `low`,
and 8 is the smallest of `high`. The output is `7 8`. If you answered `-7 8`, you forgot that a value read from
`low` still carries its minus sign.
:::

Now be the two heaps yourself. In the drawing both groups are kept in order, so that you can see the border.

::: hand show=arrivals,rest,prize,n mark=arrivals[i]
In a competition with n entries, the best `n // 4` of them (a quarter, rounded down) win a prize. `prize` holds
the scores that win, `rest` holds all the others, and both are drawn in ascending order. Seven entries are in
already, and the scores in `arrivals` follow one by one. The marker `i` shows the score that has arrived last.
It has been put into the right group, and `n` already counts it. But now `prize` holds one score too few or one
too many. Click the one score that has to cross to the other group. It crosses, and the next score arrives.
Press Done when the last score of `arrivals` has been dealt with.

```python
from bisect import insort

arrivals = [20, 90, 75, 80, 35]
rest = [12, 25, 31, 38, 44, 50]
prize = [70]
n = 7
for i in range(len(arrivals)):
    x = arrivals[i]
    n += 1
    if x > prize[0]:
        insort(prize, x)
    else:
        insort(rest, x)
    if len(prize) < n // 4:
        prize.insert(0, rest.pop())  #! pick rest[len(rest) - 1]
    elif len(prize) > n // 4:
        rest.append(prize.pop(0))  #! pick prize[0]
```

Every score that crossed was the last cell of `rest` or the first cell of `prize`. The 20 and the 35 are low
scores, and each of them brought a prize to somebody else, because with 8 and with 12 entries there was one
prize more. The 75 lost its prize when the 80 came and got it back with the next entry.
:::

## What it costs

| operation | cost | why |
|---|---|---|
| read the border | O(1) | it is on top of a heap |
| a new value | O(log n) | one push, and at most one crossing (a pop and a push) |
| n values | O(n log n) | |
| memory | O(n) | every value is kept, because it may come back |

Run both versions. Then change `2000` to `4000`: the version that sorts takes at least four times as long, the
two heaps about twice.

```python run
import heapq
import random
import time

def by_sorting(scores):
    seen, reports = [], []
    for x in scores:
        seen.append(x)
        best_first = sorted(seen, reverse=True)      # all of them, to read one
        prizes = len(seen) // 4
        reports.append(best_first[prizes - 1] if prizes else None)
    return reports

def by_two_heaps(scores):
    rest, prize, reports = [], [], []
    for n, x in enumerate(scores, start=1):
        if prize and x > prize[0]:
            heapq.heappush(prize, x)
        else:
            heapq.heappush(rest, -x)
        if len(prize) < n // 4:
            heapq.heappush(prize, -heapq.heappop(rest))
        elif len(prize) > n // 4:
            heapq.heappush(rest, -heapq.heappop(prize))
        reports.append(prize[0] if prize else None)
    return reports

rng = random.Random(1)
scores = [rng.randrange(10_000) for _ in range(2000)]
for f in (by_sorting, by_two_heaps):
    start = time.perf_counter()
    reports = f(scores)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms, last report {reports[-1]}")
```

::: note One sorted list is a fair rival
`bisect.insort` puts a new value into its place in a sorted list, and every position can then be read in O(1),
the border as well. Finding the place takes O(log n), but making room for the value shifts up to n items: O(n)
per arrival. That shift is fast in practice, so for some ten thousand values the sorted list is a good and short
answer. Name it in an interview, and say why the two heaps promise more: O(log n) per arrival, however many
values there are.
:::

## When the order rule breaks

The size rule is easy to see: count the items. The order rule breaks silently, because each heap looks perfectly
fine on its own.

::: quiz
With n scores, `prize` must hold the best `n // 4` of them and `rest` the others. After three scores `rest`
holds 70, 50 and 60, and `prize` is empty. The fourth score is a 10. The program sees that `prize` is one short
and pushes the 10 straight into `prize`, without comparing it with anything. What follows?

- [ ] Nothing bad: `prize` holds one score and `rest` three, as it should be :: The sizes are right. Now read the lowest winning score, and compare it with what is in `rest`.
- [ ] The next score that arrives repairs it, because that one is compared with the border :: The border it is compared with is now the 10. Let a 20 arrive, which is worse than everything in `rest`, and see who holds the prize afterwards.
- [x] The 10 is reported as the lowest winning score, while a 70 goes without a prize :: Right. "Every score in `rest` is at most as high as every score in `prize`" is broken, and no later step looks for the mistake. The 10 has to enter `rest`, and then the highest score of `rest`, the 70, crosses.
- [ ] The heaps repair it themselves, because a heap always keeps its items in order :: Each heap keeps its own smallest entry on top. Neither of them knows that the other one exists.
:::

So keep the two steps apart. Step 1 looks only at the border and takes care of the order. Step 2 looks only at
the sizes, and it moves nothing but the item at the border.

## Another pair of heaps: first wait, then compete

Two heaps can face each other in a second way. The items wait in one heap until their time comes, and then they
move into another heap, where a **different** key decides.

*An office has one printer. Every job is a tuple `(arrives, pages, name)`, and a page takes one minute. Whenever
the printer is free, it takes the shortest of the jobs that have arrived. If none has arrived yet, it waits for
the next one. In which order are the jobs printed?*

One heap cannot do this. Ordered by pages, it would offer a short job that has not arrived yet. Ordered by
arrival, it would offer the oldest job and not the shortest. So use one heap for each question: "who arrives
next?" and "who of those present is the shortest?" The border between the two groups is the present moment,
`now`.

```python run
import heapq

def print_order(jobs):
    future = list(jobs)                        # (arrives, pages, name): the next arrival on top
    heapq.heapify(future)
    present = []                               # (pages, arrives, name): the shortest job on top
    now = 0
    order = []
    while future or present:
        if not present:
            now = max(now, future[0][0])       # nothing to print: wait for the next arrival
        while future and future[0][0] <= now:  # everybody who has arrived crosses the border
            arrives, pages, name = heapq.heappop(future)
            heapq.heappush(present, (pages, arrives, name))
        pages, arrives, name = heapq.heappop(present)
        order.append(name)
        now += pages                           # the printer is busy until then
    return order

print(print_order([(0, 5, "A"), (1, 4, "B"), (2, 1, "C"), (3, 2, "D"), (20, 1, "E")]))
```

| `now` | cross from `future` to `present` | `present`, shortest first | printed |
|---|---|---|---|
| 0 | A | A (5 pages) | A, until minute 5 |
| 5 | B, C, D | C (1), D (2), B (4) | C, until 6 |
| 6 | nobody | D (2), B (4) | D, until 8 |
| 8 | nobody | B (4) | B, until 12 |
| 12, then 20 | E | E (1) | E, until 21 |

Here the items cross in one direction only, and each of them once. So n jobs cost O(n log n), however many of
them cross at the same moment. If all the jobs are known before the start, a sorted list and an index can take
the place of `future`. The heap is needed when new jobs are added while the printer runs.

::: predict
Every task is a tuple `(ready, rank, name)`: the minute from which it may be done, its rank (rank 1 is the most
important) and its name. In every minute one task is done. What does the program print?

```python
import heapq

waiting = [(0, 5, "a"), (0, 3, "b"), (1, 1, "c"), (2, 4, "d")]
heapq.heapify(waiting)
able = []
minute = 0
done = ""
while waiting or able:
    while waiting and waiting[0][0] <= minute:
        ready, rank, name = heapq.heappop(waiting)
        heapq.heappush(able, (rank, name))
    if able:
        done += heapq.heappop(able)[1]
    minute += 1
print(done)
```

In minute 0 only `a` and `b` are ready, and `b` has the better rank. In minute 1 `c` joins and is done at once.
In minute 2 `d` joins `a`, which is still waiting, and rank 4 comes before rank 5. So the output is `bcda`. If
you answered `cbda`, you went by rank alone: in minute 0 the task `c` was not ready yet.
:::

## Your turn

::: arrange
Build the program that keeps the best two values of a stream in `high` and all the others in `low`, and then
prints the two values at the border: the smallest of `high` and the largest of `low`. Every value goes through
`high` first here, and when `high` has one too many, its smallest value crosses.

```python
import heapq
high = []
low = []
for x in [6, 2, 9, 4, 7, 5]:
    heapq.heappush(high, x)
    if len(high) > 2:
        smallest = heapq.heappop(high)
        heapq.heappush(low, -smallest)
print(high[0], -low[0])
```
:::

::: exercise lheap05 complete
The same border, but now the organisers change the number of places while the scores come in. The loop is
written for you. Fill in where a new score enters, and the two crossings.
:::

::: exercise lheap06 write
Now all of it on your own, with the question asked about the other side of the border and with a sum in place of
a single score. Write down the size rule before you write the loop.
:::

::: explain
A program keeps a stream of numbers split into a lower and an upper group and reads the border between them
after every arrival. Why does it need a max-heap for the lower group and a min-heap for the upper group? What
would go wrong with a min-heap for both?
---
The only items that matter are the two at the border: the largest of the lower group and the smallest of the
upper group. A heap has exactly one item in a known place, its top, so each group needs the heap that puts its
border item there. With a min-heap for the lower group, the smallest of all the numbers would be on top, at the
far end from the border. Finding the item that has to cross would then mean looking through the whole group,
which is O(n) for each arrival.
:::

## How to recognise it

The signals: values keep arriving, a question is asked after every arrival, and the question is about a
**position in the sorted order that moves** as the collection grows: the best tenth, the cheapest third, the
value that a given share of all the others stays below. Write down three things: what the two groups are, the
size rule, and what has to be read at the border.

You do not need two heaps when the number of places is fixed and nothing ever leaves: one heap of the k best
will do. You do not need any heap when all the values are there and the question is asked once: sort them. And
when values also leave because they are too old, as in a moving window, a heap has no quick way to remove an
item from its middle, so the plan needs more than this lesson.

The other shape, first wait and then compete, shows in the words "from this time on" or "as soon as", together
with "the best of those that are available".

Next, use it under the clock in the gym: alg49 asks for the median of a data stream. Start with the size rule.
