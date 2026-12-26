+++
id = "heap2"
title = "Heap techniques: the best k, and the next of many"
minutes = 45
tier = "core"
requires = ["heap1"]
leads_to = ["alg47", "alg48", "alg36", "alg52"]
summary = "Keep the k best items of a stream in a heap of k items, and take the next item of several sorted sources from a heap of their fronts."
+++

**After this lesson you can** recognise the two situations in which a heap beats sorting, the best k of many
items and the next item of several sorted sources, and write each of them in a few lines with `heapq`.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A program reads ten million scores, one at a time, and must be able to say at any moment which three scores
are the largest so far. It keeps only three scores, in a heap, and it wants to decide with a single comparison
whether a new score belongs to the best three. Which of the three kept scores must be the one on top of the
heap, at `heap[0]`?

- [ ] The largest of the three: the task is about the largest scores, so it needs a max-heap :: The largest of the three is the one score that is sure to stay. Comparing a new score with it tells you whether there is a new champion. It does not tell you whether the new score beats any of the three.
- [x] The smallest of the three: a min-heap :: Right. The smallest of the best three is the one that a new score has to beat, and the one that leaves when it is beaten. Those are the only two things the program ever needs from the three.
- [ ] It does not matter: a heap of three items is tiny, so any of them can be found at once :: With three items every way is fast. But the question is which one item to compare with, and the same code must work when it keeps the best ten thousand.
:::

## Sorting answers once, a stream keeps asking

Take this task. *Scores arrive one at a time. After each arrival, report the sum of the three best scores so
far (of all the scores, while there are fewer than three).*

The obvious way keeps every score, sorts them all after each arrival and adds up the last three:

```python
def sums_by_sorting(scores):
    seen = []
    sums = []
    for x in scores:
        seen.append(x)
        sums.append(sum(sorted(seen)[-3:]))   # sorts everything seen so far, every time
    return sums
```

On `[5, 1, 9, 3, 2, 7, 8]` it returns `[5, 6, 15, 17, 17, 21, 24]`. The answers are right. The cost is the
problem: arrival number i sorts i scores, so n arrivals cost O(n² log n) time, and every score is kept for
ever, O(n) memory.

Look at what is wasted. Once the 3 has arrived, the 1 is no longer among the best three, and it never will be
again: scores only arrive, none ever leaves, so there will always be three scores that beat it. The sort goes on
putting the 1 in its place all the same, at every later arrival. Only three scores can still matter: the best
three so far.

So keep those three and nothing else. A new score belongs to them if it beats the worst of the three, and
then that worst one is out for good. "The worst of the best three" is wanted again and again, while the three
keep changing. That is the job of a heap, with the worst of the three on top.

## Technique 1: a heap of the k best so far

1. **Keep at most k items in a heap, the worst of them on top.** For the k largest that is a plain min-heap:
   its smallest item is the worst of the best.
2. **Fill.** The first k items go in without a question.
3. **Challenge the top.** Every later item is compared with `heap[0]` and with nothing else. If it is better,
   it takes the place of the top. If it is not, it is forgotten at once.

For step 3, `heapq` has a function that does the exchange in one call: `heapq.heapreplace(heap, x)` removes
the smallest item, puts `x` in, and returns the item that it removed. Inside, it puts `x` at the root and
sifts it down, which is the second half of a pop from the last lesson: O(log k) for a heap of k items. A
`heappop` followed by a `heappush` leaves the same items in the heap, with about twice the work.

Run both versions. Then change `2000` to `4000` and run again: the sorting version takes about four times as
long, the heap version about twice.

```python run
import heapq
import random
import time

def sums_by_sorting(scores):
    seen = []
    sums = []
    for x in scores:
        seen.append(x)
        sums.append(sum(sorted(seen)[-3:]))
    return sums

def best_three_sums(scores):
    heap = []                                 # 1. at most 3 scores, the worst of them on top
    total = 0                                 # the sum of the scores in the heap
    sums = []
    for x in scores:
        if len(heap) < 3:
            heapq.heappush(heap, x)           # 2. fill
            total += x
        elif x > heap[0]:                     # 3. challenge the top
            out = heapq.heapreplace(heap, x)  #    the worst leaves, x takes its place
            total += x - out
        sums.append(total)
    return sums

print(best_three_sums([5, 1, 9, 3, 2, 7, 8]))

rng = random.Random(1)
scores = [rng.randrange(1000) for _ in range(2000)]
for f in (sums_by_sorting, best_three_sums):
    start = time.perf_counter()
    result = f(scores)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms (last sum {result[-1]})")
```

Here is `best_three_sums` on `[5, 1, 9, 3, 2, 7, 8]`, one row per arrival:

| `x` | `heap[0]` before | what happens | in the heap afterwards | `total` |
|---|---|---|---|---|
| 5 | | fill | 5 | 5 |
| 1 | | fill | 1, 5 | 6 |
| 9 | | fill | 1, 5, 9 | 15 |
| 3 | 1 | 3 > 1: the 1 leaves | 3, 5, 9 | 17 |
| 2 | 3 | 2 is not better: forgotten | 3, 5, 9 | 17 |
| 7 | 3 | 7 > 3: the 3 leaves | 5, 7, 9 | 21 |
| 8 | 5 | 8 > 5: the 5 leaves | 7, 8, 9 | 24 |

Step through the same loop on other scores. The heap is drawn as a list and as its tree. Decide each time
whether the new score gets in, and which score is on top once it has.

::: trace heap=heap
The heap never grows beyond three items, and the root of its tree is always the worst of the three.

```python
import heapq

scores = [6, 2, 9, 4, 1, 8, 7]
heap = []
total = 0
sums = []
for x in scores:
    if len(heap) < 3:
        heapq.heappush(heap, x)
        total += x
    elif x > heap[0]:  #? x > heap[0]
        out = heapq.heapreplace(heap, x)  #? heap[0]
        total += x - out
    sums.append(total)
print(sums)
```

The 1 was turned away with one comparison and touched nothing. Each score that got in pushed out the worst
of the three, and the next worst came to the top by itself. Seven scores went past, and the heap never
held more than three of them.
:::

::: predict
This loop keeps the best three numbers of a stream in a min-heap. `heapq.heapreplace(heap, x)` removes the
smallest item of the heap and puts `x` in, and `entered` counts the numbers that got in after the heap was
full. What does the program print?

```python
import heapq

heap = []
entered = 0
for x in [4, 8, 2, 9, 5, 7]:
    if len(heap) < 3:
        heapq.heappush(heap, x)
    elif x > heap[0]:
        heapq.heapreplace(heap, x)
        entered += 1
print(entered, sum(heap))
```

After 4, 8 and 2 the heap is full and its top is 2. The 9 beats the 2, and the top becomes 4. The 5 beats the
4, and the top becomes 5. The 7 beats the 5. So three numbers got in, and the heap ends with 7, 8 and 9, which
add up to 24. If you counted one number, the 9, you compared each new number with the largest of the three. A
new number only has to beat the top, and in this technique the top is the worst of the best.
:::

**When the best is the smallest.** For the k cheapest prices the worst of the best is the most expensive of
them, and that one has to be on top. `heapq` only puts the smallest item on top, so store every price negated,
as in the lesson on `heapq`: the most expensive of the kept prices is then the smallest number in the heap.

| you want | on top of the heap | store |
|---|---|---|
| the k largest | the smallest kept item | `x` |
| the k smallest | the largest kept item | `-x` |

The rule is the same in both rows: **the top is the worst of the best**, because that is the item which a new
one has to beat.

## What it costs, and when sorting is the better tool

| | time | extra memory | all items needed at once |
|---|---|---|---|
| `sorted(items, reverse=True)[:k]` | O(n log n) | O(n) | yes |
| a heap of the k best | O(n log k) | O(k) | no |

Every item costs one comparison with the top, and only an item that gets in costs a `heapreplace` of
O(log k). The heap holds k items however long the stream is, so the stream may be larger than the memory, or
may never end.

Be fair to sorting. If all the items are in a list and the question is asked once,
`sorted(items, reverse=True)[:k]` is one line and O(n log n), and for a few thousand items it is the right
answer. The library also has `heapq.nlargest(k, items)` and `heapq.nsmallest(k, items)`, which run this
technique for you and return the k items in order. Write the heap yourself when the items arrive as a stream,
when an answer is needed after every arrival, or when something has to happen each time an item gets in or
drops out, as with the running total above.

::: quiz
For three of these tasks it is a perfectly good answer to sort the items once and cut off the first k. Which
task needs a heap that holds only the k best items so far?

- [ ] Find the five best of the 300 marks of an exam, which are in a list :: Three hundred items that are all there, and one question: `sorted(marks, reverse=True)[:5]` is one line and takes no time worth measuring.
- [ ] Print the 5000 names in a file in alphabetical order :: Here all the items are wanted, in order. That is sorting itself. A heap of the k best is for a few items out of many.
- [x] Show the ten highest readings so far of a sensor that never stops sending :: Right. The readings never all exist at once, so there is nothing to sort, and an answer is wanted all the time. A heap of ten with the lowest of them on top handles each reading with one comparison.
- [ ] Find the three cheapest of the 40 products on a page :: Forty items, all there. Sorting them, or calling `heapq.nsmallest(3, ...)`, is the plain way.
:::

## Technique 2: the next of many

The second situation: several sources, and each of them is already in order. You want their items in overall
order, or only the first few.

*Three bus lines stop at one square. The timetable of each line lists its departure minutes in ascending
order. What are the next five departures from the square, whatever the line?*

```text
line 0:    4    9   15
line 1:    2   11
line 2:    6    7    8
```

The obvious way pours all the minutes into one list and sorts it. For N minutes in total that costs
O(N log N), it reads every timetable to its end to find five departures, and it throws away the order that
each timetable already has.

Now look at the picture. The next departure from the square has to be the first departure of one of the
lines: 4, 2 or 6. Call the first item of a source that has not been handed over yet its **front**. With k
sources there are only k fronts, and the next item overall is the smallest of them. When the 2 has been handed
over, line 1 has a new front, 11, and the other fronts are unchanged. "The smallest of k items, again and
again, while one of them is replaced" is once more the job of a heap.

1. **Push the front of every source**, as a tuple `(value, source, position)`.
2. **Pop: hand over the smallest front.**
3. **Push the next item of the same source**, if it has one.

Run it. Then let line 1 leave at minute 6 as well (change `[2, 11]` to `[2, 6]`) and look at the order of the
two departures at minute 6.

```python run
import heapq

def next_departures(timetables, n):
    heap = []
    for line, times in enumerate(timetables):
        if times:
            heapq.heappush(heap, (times[0], line, 0))         # 1. the front of every source
    out = []
    while heap and len(out) < n:
        minute, line, pos = heapq.heappop(heap)               # 2. hand over the smallest front
        out.append((minute, line))
        if pos + 1 < len(timetables[line]):
            following = timetables[line][pos + 1]
            heapq.heappush(heap, (following, line, pos + 1))  # 3. the next item of the same source
    return out

print(next_departures([[4, 9, 15], [2, 11], [6, 7, 8]], 5))
```

| handed over | pushed after it | fronts in the heap afterwards |
|---|---|---|
| (start) | 4, 2 and 6 | 2, 4, 6 |
| 2, from line 1 | 11 | 4, 6, 11 |
| 4, from line 0 | 9 | 6, 9, 11 |
| 6, from line 2 | 7 | 7, 9, 11 |
| 7, from line 2 | 8 | 8, 9, 11 |
| 8, from line 2 | nothing: line 2 has run out | 9, 11 |

Line 2 delivered three times in a row, because each time its new front was still the smallest. The minutes 9,
11 and 15 were never needed, and 15 was never even read.

Step through it on other timetables. Before each push, say which minute enters the heap.

::: trace
`tables` holds one timetable per line. The heap holds one tuple `(minute, line, position)` for each line that
still has a departure to offer.

```python
import heapq

tables = [[3, 12, 14], [5, 6], [8, 9, 10]]
heap = []
for line, times in enumerate(tables):
    heapq.heappush(heap, (times[0], line, 0))
out = []
while len(out) < 5:
    minute, line, pos = heapq.heappop(heap)
    out.append(minute)
    if pos + 1 < len(tables[line]):
        following = tables[line][pos + 1]  #? following
        heapq.heappush(heap, (following, line, pos + 1))
print(out, len(heap))
```

After the 3, line 0 sent its 12 into the heap, where it waited while the other two lines delivered. When the 6
was handed over, line 1 had nothing left, so nothing was pushed and the heap shrank to two entries. The heap
never held more than three tuples, one per line.
:::

Now be the heap yourself.

::: hand show=a,b,c,out mark=a[i] mark=b[j] mark=c[k]
Three bus lines stop at one square. The lists `a`, `b` and `c` are their timetables: departure minutes in
ascending order. The marker under each list (`i`, `j` and `k`) shows its front, the first departure of that
line that has not been handed over yet. Hand over the next six departures from the square in order of time:
each time, click the cell with the smallest of the fronts. It is added to `out`, and the marker of that list
moves on. A list whose marker stands behind its last cell has run out and has no front. Press Done when `out`
holds six departures.

```python
a = [3, 10, 12]
b = [5, 6, 20]
c = [8, 9]
out = []
i = j = k = 0
END = 10**9
while len(out) < 6:
    x = a[i] if i < len(a) else END
    y = b[j] if j < len(b) else END
    z = c[k] if k < len(c) else END
    if x <= y and x <= z:
        out.append(a[i])  #! pick a[i]
        i += 1
    elif y <= z:
        out.append(b[j])  #! pick b[j]
        j += 1
    else:
        out.append(c[k])  #! pick c[k]
        k += 1
```

For each departure you looked at three cells at most, never at the whole lists. Those marked cells are what
the heap holds: one entry per list. After the 5, list `b` delivered again at once, because its new front, 6,
was still the smallest. When `c` had run out, two fronts were left, and 12 and 20 were never needed.
:::

**Cost.** Each item is pushed once and popped once, on a heap that never holds more than k entries. Handing
over all N items of k sources costs O(N log k), against O(N log N) for sorting everything, and the heap is
O(k) extra memory. If only the first n items are wanted, the cost is O((k + n) log k), and the rest of the
sources is never read. A source need not be a list: anything that can produce its next item will do, such as a
file that is read line by line, or a rule like "every 6 minutes". For sorted inputs that are read to the end,
the library has this loop ready as `heapq.merge`, which hands the items over one at a time.

## What settles a tie in the heap

The entries of the heap are tuples, and Python compares tuples element by element: the second elements are
looked at only when the first ones are equal, the third only when the first two are equal. In
`(minute, line, pos)` two lines that leave in the same minute tie on the first element, and the line number
settles it: that is why line 1 came before line 2 at minute 6 in the experiment above. Line numbers are all
different, so a comparison never gets as far as `pos`.

That middle element does a second job. Suppose the entries were `(minute, info)`, with a dict `info` for each
departure. As long as all the minutes differ, everything works. The first time two entries with the same
minute are compared, Python has to compare two dicts with `<`, and dicts have no order: `TypeError`, perhaps
after days of running. The rule: **put a number that is different for every entry in front of anything that
cannot be compared.** The number of the source will do, or a running count.

::: quiz
A program keeps departures in a heap as tuples `(minute, info)`, where `info` is a dict:

```python
import heapq

heap = []
heapq.heappush(heap, (7, {"to": "Zoo"}))
heapq.heappush(heap, (9, {"to": "Port"}))
heapq.heappush(heap, (7, {"to": "Dock"}))
```

The first two pushes work. What does the third push do?

- [ ] It works: a heap looks only at the first element of each tuple :: Python compares tuples element by element and stops at the first difference. What does it have to look at when both first elements are 7?
- [x] It raises `TypeError`: the two 7s tie, so the dicts are compared :: Right. The new tuple is compared with its parent, `(7, {"to": "Zoo"})`. The first elements are equal, so Python tries `<` on two dicts, which they do not support. With `(minute, count, info)` and a different count for every entry, the dicts are never reached.
- [ ] It works, and the two 7s will come out in the order in which they went in :: A heap does not remember the order of arrival. A tie is settled by comparing the next elements of the tuples, and here those are dicts.
- [ ] It raises `TypeError`, as any push of a tuple with a dict in it would :: The second push has a dict in it too, and it works: 9 and 7 differ, so the comparison stops before it reaches the dicts.
:::

::: predict
Here the sources are rules, not lists: line 0 leaves every 4 minutes, line 1 every 6 minutes and line 2 every
9 minutes, each for the first time after one full interval. The heap holds one tuple `(minute, line)` per
line. What does this print?

```python
import heapq

every = [4, 6, 9]
heap = [(gap, line) for line, gap in enumerate(every)]
heapq.heapify(heap)
out = []
while len(out) < 6:
    minute, line = heapq.heappop(heap)
    out.append(minute)
    heapq.heappush(heap, (minute + every[line], line))
print(out)
```

The fronts start as 4, 6 and 9. Each pop hands over the smallest front, and the same line pushes its next
departure: after the 4, line 0 offers 8; after the 6, line 1 offers 12; after the 8, line 0 offers 12 as
well. So the two 12s are both handed over, line 0 first because of its smaller line number. These sources
never run out, so they could not be poured into one list and sorted.
:::

## A third use, in words: what finishes next

A heap also keeps events in order of time. When several things run at once (jobs on machines, calls on
telephone lines, meetings in rooms), put the time at which each of them ends into a min-heap. Its top is then
the next thing to finish, and nothing else has to be watched. Before something new starts, look at the top: if
that end time has passed, pop it, because its machine, line or room is free again. You will write this in the
gym, in alg52, together with sorting the events by the time at which they start.

::: note Two shortcuts you will meet in other people's code
`heapq.heappushpop(heap, x)` pushes `x` and then pops the smallest item, in one call. On a full heap of the k
largest it does the whole of "challenge the top" without an `if`: when `x` is no better than the top, it is
`x` itself that comes straight back out. Another common way to write technique 1 is to push every item and to
pop once whenever the heap holds k + 1 items. All of these keep the same k items. They differ only in how much
work an item costs that does not get in.
:::

::: note Coming from Java or C++
In Java both techniques use a `PriorityQueue`, in C++ a `std::priority_queue`, and you would hand either of
them a comparator to say which item is on top. `heapq` takes no comparator. The order is whatever `<` says
about the entries, so you shape the entry: negate a number to turn its order round, put the deciding value
first in a tuple, and add a count where ties must not reach the rest. Also remember that C++ puts the largest
item on top by default, while Java and Python put the smallest there.
:::

## Your turn

::: arrange
Build the program that keeps the best two readings of a stream and counts the readings that were turned away
at once: a reading that does not beat the worst of the best two never enters the heap. It prints that count
and the sum of the two readings that are left.

```python
import heapq
heap = []
turned_away = 0
for x in [14, 3, 9, 20, 5, 17]:
    if len(heap) < 2:
        heapq.heappush(heap, x)
    elif x > heap[0]:
        heapq.heapreplace(heap, x)
    else:
        turned_away += 1
print(turned_away, sum(heap))
```
:::

::: exercise lheap03 complete
The best k again, but now the best are the cheapest, and every price comes with a shop. The loop is written for
you. Fill in the heap entry, the fill and the challenge.
:::

::: exercise lheap04 write
Now the next of many on your own, with a twist: nothing is collected. Decide first what goes on the heap, and
what you have to remember about the departure that was handed over last.
:::

::: explain
Three sorted lists hold a million numbers each, and you need the ten smallest numbers of all three together.
Why is a heap of the three fronts a better plan than putting everything into one list and sorting it? And when
would sorting everything be the reasonable choice?
---
The ten smallest numbers are found after ten pops, and each pop looks only at the three fronts: a few dozen
steps and three entries of memory, and almost all of the three million numbers are never read. Sorting would
read and order three million numbers to use ten of them, and it ignores that each list is sorted already.
Sorting everything is reasonable when the lists are short, or when all the numbers are wanted in order and fit
in memory: then it is O(N log N) against O(N log k), and one line of code.
:::

## How to recognise it

Reach for **a heap of the k best** when a problem asks for the k largest, smallest or nearest of many items,
k is much smaller than the number of items, and the items arrive one by one or an answer is needed along the
way. The signal words are "the top k", "the k closest", "the k-th largest". The heap holds k items and its top
is the worst of them.

Reach for **a heap of fronts** when the input is several sequences that are each in order already, and the
problem wants their items in overall order: "merge", "the next one", "the smallest across all of them". The
heap holds one entry per sequence.

Neither applies when you need the single best item (one variable and one pass), or everything in order once
(sort). And when the best item of a moving window is wanted, use the deque kept in order from the lesson on
queues: there the items leave by age, and a heap cannot remove an item that is not on top.

Next, use them under the clock in the gym: alg47 and alg48 ask for the best k, alg36 for the next of many
with linked lists as the sources, and alg52 for a heap of end times.
