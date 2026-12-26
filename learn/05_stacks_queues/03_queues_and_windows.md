+++
id = "stk3"
title = "Queues: first come, first served, and the best of a moving window"
minutes = 45
tier = "core"
requires = ["pyds4", "stk2", "win1"]
leads_to = ["alg18"]
summary = "Forget what is too old with a deque, and keep the smallest or largest value of a moving window at its front."
+++

**After this lesson you can** handle items in the order in which they arrived with a deque, forget everything
older than a given time at a cost of O(1) per item, and keep the smallest or the largest value of a moving
window ready in O(1) with a deque kept in order, O(n) for the whole input.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Events arrive at the times in the list. Work out what this prints. A reminder: `popleft()` removes the item at
the left end of a deque, and `recent[0]` reads that item.

```python
from collections import deque

recent = deque()
for t in [0, 1, 3, 6, 7, 9]:
    while recent and recent[0] <= t - 5:
        recent.popleft()
    recent.append(t)
print(list(recent))
```

Before each new time is appended, the loop removes from the left every time that lies 5 or more before it.
At 6 it removes 0 and 1. At 7 nothing is old enough. At 9 it removes 3. What is left is every event of the
last 5 time units, in the order of arrival. The loop only ever looks at the left end, and that is enough,
because the oldest time is always there.
:::

## A queue forgets from the front

A reminder from the lesson on stacks and queues: a queue hands out its items in the order in which they
arrived, first come, first served. In Python it is a `collections.deque`: `append(x)` adds at the right end,
the back, and `popleft()` removes at the left end, the front. Both are O(1).

Serving in order of arrival is one use of a queue. The other is **forgetting in order of arrival**. Many
programs care only about recent items: the requests of the last minute, the messages of the last 30 seconds.
When the items arrive in time order, the oldest one is at the front. So everything that has become too old
sits together at the front, and nothing has to be searched for.

A worked example. *A server accepts a request only if it has accepted fewer than `limit` requests during the
last `period` seconds. An earlier request at time `s` still counts at time `t` when `t - s < period`. The
requests arrive in time order. Return the times of the requests that are accepted.*

The slow way keeps every accepted time in a list and counts the recent ones for each new request. That scans
up to n times for each of n requests. With a queue, three steps do it:

1. **Drop from the front what is too old.**
2. **Answer from what is left.**
3. **Append the new item at the back.**

```python
from collections import deque

def accepted_times(times, limit, period):
    recent = deque()                 # the accepted requests that still count, oldest at the front
    accepted = []
    for t in times:
        while recent and recent[0] <= t - period:
            recent.popleft()         # 1. drop from the front what is too old
        if len(recent) < limit:      # 2. answer from what is left
            recent.append(t)         # 3. append the new item at the back
            accepted.append(t)
    return accepted
```

With `limit = 2` and `period = 10`, on the times `[0, 1, 2, 3, 10, 11, 12, 20]`:

| `t` | dropped from the front | `recent` at the decision | accepted? | `recent` afterward |
|---|---|---|---|---|
| 0 | | empty | yes | 0 |
| 1 | | 0 | yes | 0 1 |
| 2 | | 0 1 | no, two still count | 0 1 |
| 3 | | 0 1 | no | 0 1 |
| 10 | 0 | 1 | yes | 1 10 |
| 11 | 1 | 10 | yes | 10 11 |
| 12 | | 10 11 | no | 10 11 |
| 20 | 10 | 11 | yes | 11 20 |

The function returns `[0, 1, 10, 11, 20]`. A refused request is never appended: only accepted requests count
against the limit.

Step through it with other numbers. The view asks what the deque holds after each of the first drops, and
whether each of the first three requests gets in.

::: trace queue=recent
Old times leave at the front, and an accepted time joins at the back.

```python
from collections import deque

times = [1, 2, 3, 6, 7, 12]
limit, period = 2, 5
recent = deque()
accepted = []
for t in times:
    while recent and recent[0] <= t - period:
        recent.popleft()  #? list(recent)
    if len(recent) < limit:  #? len(recent) < limit
        recent.append(t)
        accepted.append(t)
print(accepted)
```

The request at 3 was refused, because 1 and 2 still counted. At 12 two old times left in one round, one after
the other. The times in the deque always rise from the front to the back, because that is how they arrived.
:::

**Cost.** The `while` loop inside the `for` loop is the situation of the last lesson. Each time is appended
at most once and removed at most once, so n requests cost at most 2n deque operations: O(n) for all of them,
which is O(1) per request when the cost is spread over the run. The deque here never holds more than `limit`
times.

::: quiz
Requests arrive in time order. A deque `recent` holds the times of the recent ones, with the oldest at the
left. To forget every request that is 60 seconds old or older, the code looks only at the left end:

```python
while recent and recent[0] <= t - 60:
    recent.popleft()
```

Why is it safe not to look at the rest of the deque?

- [ ] Because a deque keeps its items sorted :: A deque keeps its items in the order in which you appended them. It never sorts anything. So why are these items in order all the same?
- [x] Because the times were appended in rising order, so nothing behind the front is older :: Right. If the front is still recent, everything behind it arrived later and is more recent still.
- [ ] Because an old time further back is caught in a later round, when it reaches the front :: Then a request that is too old would stay in the deque for a while, and whatever is read from the deque in the meantime would be wrong. It cannot happen here: can a time behind the front be older than the front?
:::

## You cannot subtract a minimum

In the lesson on windows of fixed size, a window of k values slid along a list, and its sum was updated in two
steps: add the value that enters, take off the value that leaves. Now ask for the smallest value of the window.

```text
window         sum                  smallest
[4, 9, 6]      19                   4
[9, 6, 7]      19 - 4 + 7 = 22      ?
```

::: quiz
A window of three values slides over a list. It held 4, 9, 6, and its smallest value was 4. Now the 4 leaves
and a 7 enters. What does a program need in order to find the smallest value of the new window?

- [ ] The old smallest value and the new value: the answer is the smaller of 4 and 7 :: That works while the old smallest value is still inside the window. Here the 4 is the value that left.
- [ ] The old smallest value, the value that left and the value that entered, as for a sum :: A sum can be corrected because subtracting undoes adding. Nothing undoes a minimum: once the 4 is gone, the numbers 4 and 7 do not say whether the smallest is now 6, 7 or 9.
- [x] The other values that are still in the window, or a structure that has kept the candidates ready :: Right. The old minimum says nothing about the second smallest value. Either you look at the window again, or you have prepared for this moment.
:::

Looking at the window again means `min` of k values at every step. That is about n × k comparisons in total:

| n values | window size k | comparisons with `min` of every window |
|---|---|---|
| 100,000 | 100 | about 10,000,000 |
| 100,000 | 50,000 | about 2,500,000,000 |

## The idea: keep only the values that can still win

The way out is to prepare. Keep, at all times, the short list of values that could still become the smallest
value of some window. Most values cannot.

Take the window `[4, 9, 6]` again, at the moment the 6 arrives. From now on the 9 is beaten for good. The 6 is
smaller, and it arrived later, so it will still be in the window on every step on which the 9 is. There will
never be a window whose smallest value is that 9. Drop it at once.

In general: **a value can never again be the smallest of the window once a smaller or equal value has arrived
after it.** So each arrival removes every earlier value that it beats. What is left is a list of candidates in
order of arrival in which the values rise: 4, 6. The first of them is the smallest value of the window. And
it stays the answer until it slides out of the window. Then the next candidate takes over.

Candidates leave at both ends: beaten ones at the back, where the new value arrives, and the one that has
become too old at the front. That needs a deque. Interviewers call it a **monotonic deque**: its values only
ever go one way, here upward from the front to the back.

The steps, for each new item:

1. **Drop from the back what the new item beats.** While the item at the back is larger than the new one, or
   equal to it: remove it.
2. **Append the new item at the back.**
3. **Drop from the front what has left the window.**
4. **Read the front.** It is the smallest value of the window.

A worked example that uses the window's smallest value inside another question. *`prices[j]` is the price on
day `j`. Among all stretches of `k` days in a row, find the one whose lowest price is as high as possible, and
return that lowest price.*

```python
from collections import deque

def best_lowest(prices, k):
    window = deque()                    # positions of the candidates; prices rise front to back
    best = None
    for j, x in enumerate(prices):
        while window and prices[window[-1]] >= x:
            window.pop()                # 1. drop from the back what the new item beats
        window.append(j)                # 2. append the new item at the back
        if window[0] <= j - k:
            window.popleft()            # 3. drop from the front what has left the window
        if j >= k - 1:                  # the window is full: it covers positions j - k + 1 to j
            lowest = prices[window[0]]  # 4. read the front
            if best is None or lowest > best:
                best = lowest
    return best
```

The deque holds positions, as the stack of the last lesson did. `prices[window[0]]` gives the value back, and
step 3 needs the position: `window[0] <= j - k` asks whether the front is too old. One `if` is enough there,
because the window moves by one place per round, so at most one position leaves.

On `[4, 9, 6, 7, 3, 8, 5]` with `k = 3`:

| `j` | `x` | dropped from the back | dropped from the front | `window` afterward | prices there | lowest of the window |
|---|---|---|---|---|---|---|
| 0 | 4 | | | [0] | 4 | window not full |
| 1 | 9 | | | [0, 1] | 4 9 | window not full |
| 2 | 6 | 1 (the 9) | | [0, 2] | 4 6 | 4 |
| 3 | 7 | | 0 (the 4 has left) | [2, 3] | 6 7 | 6 |
| 4 | 3 | 3 and 2 (the 7 and the 6) | | [4] | 3 | 3 |
| 5 | 8 | | | [4, 5] | 3 8 | 3 |
| 6 | 5 | 5 (the 8) | | [4, 6] | 3 5 | 3 |

The function returns 6, for the days with the prices 9, 6, 7. In the row for `j = 3` the 4 leaves, and the next
candidate, the 6, is already waiting behind it. Nobody had to search for it.

Run both versions. Then change `k` from `2000` to `4000` and run again: the slow one takes about twice as
long, the deque version does not change.

```python run
import random
import time
from collections import deque

def best_lowest_slow(prices, k):
    best = None
    for i in range(len(prices) - k + 1):
        lowest = min(prices[i:i + k])      # looks at k prices, for every window
        if best is None or lowest > best:
            best = lowest
    return best

def best_lowest(prices, k):
    window = deque()
    best = None
    for j, x in enumerate(prices):
        while window and prices[window[-1]] >= x:
            window.pop()
        window.append(j)
        if window[0] <= j - k:
            window.popleft()
        if j >= k - 1:
            lowest = prices[window[0]]
            if best is None or lowest > best:
                best = lowest
    return best

random.seed(1)
prices = [random.randrange(1000) for _ in range(20_000)]
k = 2000
for f in (best_lowest_slow, best_lowest):
    start = time.perf_counter()
    result = f(prices, k)
    print(f"{f.__name__}: {result}, {(time.perf_counter() - start) * 1000:.1f} ms")
```

Now step through it on a shorter list. The view asks for the lowest price of the window straight after the old
front has left, and for `best` each time a full window has been read.

::: trace queue=window
The deque holds positions. The prices at those positions rise from the front to the back.

```python
from collections import deque

prices = [5, 2, 6, 4, 7, 6]
k = 3
window = deque()
best = 0
for j, x in enumerate(prices):
    while window and prices[window[-1]] >= x:
        window.pop()
    window.append(j)
    if window[0] <= j - k:
        window.popleft()  #? prices[window[0]]
    if j >= k - 1:
        best = max(best, prices[window[0]])  #? best
print(best)
```

The 2 at position 1 was the lowest price of two windows. When it left, the 4 behind it took over at once. The
last price, 6, removed the 7 from the back and stopped at the 4, which is smaller and stays at the front.
:::

::: predict
A deque of positions is kept so that the values at those positions rise from its front to its back. Trace it
on paper, writing the deque after each round. What does it print?

```python
from collections import deque

nums = [2, 6, 4, 5, 7, 3]
k = 3
window = deque()
fronts = []
for j, x in enumerate(nums):
    while window and nums[window[-1]] >= x:
        window.pop()
    window.append(j)
    if window[0] <= j - k:
        window.popleft()
    fronts.append(nums[window[0]])
print(fronts)
```

Each entry of `fronts` is the smallest of the last three values, or of all the values so far while there are
fewer than three. The 4 removes the 6 from the back. In the round with `j = 3`, the 2 at position 0 is too old,
so it is dropped from the front and the 4 takes over. The 3 at the end removes 7, 5 and 4. The likely mistake
is to keep the 2 for too long: it is the smallest of three windows only.
:::

**Cost.** The count is the one from the stack kept in order. Each position is appended exactly once and
removed at most once, either from the back or from the front. So n values cost at most 2n deque operations:
O(n) time in total, O(1) amortized per step, whatever k is. The deque never holds more than k positions, so
the extra space is O(k).

For the **largest** value of the window, turn the comparison of step 1 round: drop from the back what is
smaller than the new item, or equal to it. Then the values fall from the front to the back, and the front is
the largest.

::: quiz
A window of k values slides over a list of n values. In each round the code removes items from the back of a
deque with a `while` loop, appends one position, and removes at most one position from the front. What do all
the rounds cost together?

- [ ] O(n k): a single round can remove up to k items from the back :: A single round can, yes. But an item that is removed is gone. Count how often one position can be appended and removed over the whole run.
- [ ] O(n log k): keeping the deque in order is a kind of sorting :: Nothing is sorted. The order comes for free: an arrival removes every item behind which it would be out of order.
- [x] O(n): each position is appended once and removed at most once :: Right. At most n appends and n removals whatever the values are, the same count as for the stack kept in order.
- [ ] O(k): the deque never holds more than k positions :: That is its size, which is the extra memory. The loop still visits all n values.
:::

::: note Coming from Java or C++
`collections.deque` plays the part of `ArrayDeque` in Java and `std::deque` in C++. You need `append` and
`pop` at the back (`addLast` and `pollLast`, or `push_back` and `pop_back`), `popleft` at the front
(`pollFirst`, or `pop_front`), and `d[0]` and `d[-1]` to read the two ends (`peekFirst` and `peekLast`, or
`front()` and `back()`). Java's `poll` and `peek` methods return `null` on an empty deque. Python raises
`IndexError`, so test `while window and ...` first. A `PriorityQueue` can also give the smallest value of a
window, but it cannot remove the value that leaves in O(log k), so the usual heap solution is longer and costs
O(n log n). The deque kept in order is shorter and faster.
:::

## Your turn

::: arrange
One register serves customers in the order in which they arrive. Each pair is (arrival time, minutes of service).
`free_at` is the time at which the register will have finished everyone who has arrived so far, and the deque
holds, for each customer still in the shop, the time at which that customer will be finished. Build the
program that prints how many customers are in the shop right after each arrival.

```python
from collections import deque
line = deque()
free_at = 0
for t, minutes in [(0, 4), (1, 2), (2, 2), (3, 1), (9, 1)]:
    while line and line[0] <= t:
        line.popleft()
    free_at = max(free_at, t) + minutes
    line.append(free_at)
    print(len(line))
```
:::

::: exercise lstk05 complete
The deque kept in order, with the four steps numbered. The loop is written for you. Fill in steps 1, 3 and 4.
:::

::: exercise lstk06 write
Now on your own, and with a twist: you need the lowest and the highest value of every window at the same
time. Decide first what each deque holds and in which direction its values run.
:::

::: explain
A deque is kept in order so that its front is always the smallest value of a moving window. When a new value
arrives, every earlier value that is larger than it, or equal to it, is thrown away from the back, although
those values are still inside the window. Why is it safe to throw them away?
---
The new value arrived later, so it stays in the window for at least as long as any earlier value: every future
window that contains the older value contains the newer one as well. In all of those windows the newer value
is no larger, so the older one can never be the smallest again, or at best ties with it. Throwing it away
loses nothing, and it keeps the values in the deque rising, which is what puts the smallest at the front.
:::

## How to recognize it

Reach for a plain queue when items must be handled or forgotten in the order in which they arrived: "first
come, first served", "the requests of the last 60 seconds", "expires after". The pattern is append on the
right, drop from the left.

Reach for a deque kept in order when a problem needs the **smallest or largest** value of a window that moves:
"the lowest price of any k days in a row", "the highest reading of the last minute". The slow solution calls
`min` or `max` on almost the same k items again and again.

It does not apply in three neighboring cases. If the window needs a sum or a count, update it as in the
lesson on windows of fixed size: no deque. If nothing ever leaves ("the lowest price so far"), one variable is
enough. And if the question is whether every value of a stretch passes a test ("k days in a row above 20
degrees"), count how long the current run of passing values is: one counter.

Next, use it under the clock in the gym: alg18 asks for the largest value of every window of size k, which is
this lesson's deque on its own.
