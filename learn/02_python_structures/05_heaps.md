+++
id = "pyds5"
title = "Heaps: always know the smallest"
minutes = 40
tier = "core"
requires = ["cost1", "pyds1"]
leads_to = ["py05"]
summary = "Use heapq to take the smallest item again and again in O(log n) while new items keep arriving."
+++

**After this lesson you can** use `heapq` to take the smallest (or the largest, or the most urgent) item again
and again while new items keep arriving, say what each heap operation costs and why, and explain why a heap is
not a sorted list.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A program keeps n numbers in a plain, unsorted list. Again and again it has to remove the smallest number, and
new numbers arrive in between. What does one "remove the smallest" cost?

- [ ] O(1): `min` is built in, so it is instant :: Built in means written in C, which makes every step faster. It does not make the steps fewer. How could `min` know that it has found the smallest value without looking at every item?
- [x] O(n): every item has to be looked at :: Right. `min(items)` reads every item, and `items.remove(x)` then scans for `x` and shifts what comes after it. Doing that n times is O(n²). A heap does each removal in O(log n).
- [ ] O(log n): halve the list each time :: Halving needs an order to rely on. In an unsorted list the smallest value can be anywhere, so no half can be thrown away unseen.
:::

## The need: the smallest, again and again, while items arrive

Picture a list of jobs, each with a number, where the job with the smallest number must be done next. While you
work, new jobs come in. There are two obvious ways to store the jobs:

| way to store the jobs | add a job | take the smallest job |
|---|---|---|
| an unsorted list | O(1): `append` | O(n): `min` scans, `remove` scans and shifts |
| a list that is sorted again after every arrival | at least O(n): a sort has to look at every item | O(1): `pop()`, if the smallest is kept at the end |
| **a heap** | **O(log n)** | **O(log n)** |

In both of the obvious ways, one of the two operations costs n steps, so n jobs cost O(n²) in total. A heap is a
way of arranging the items inside a list so that both operations cost about log₂ n steps. A reminder: log₂ n is
the number of times you can halve n before you reach 1, which is about 10 for a thousand items and about 20
for a million.

Run the three ways. Each one starts with n numbers and then, n times, takes the smallest and adds a new one.
Then change `4000` to `8000` and run again: the first two take about four times as long, the heap about twice.

```python run
import heapq
import random
import time

def with_min(start, arrivals):
    items = list(start)
    total = 0
    for x in arrivals:
        smallest = min(items)          # looks at every item
        items.remove(smallest)         # scans and shifts
        total += smallest
        items.append(x)
    return total

def with_sort(start, arrivals):
    items = list(start)
    total = 0
    for x in arrivals:
        items.sort(reverse=True)       # looks at every item, every time
        total += items.pop()           # the smallest is at the end
        items.append(x)
    return total

def with_heap(start, arrivals):
    items = list(start)
    heapq.heapify(items)
    total = 0
    for x in arrivals:
        total += heapq.heappop(items)  # about log n steps
        heapq.heappush(items, x)       # about log n steps
    return total

n = 4000
rng = random.Random(1)
start = [rng.randrange(1_000_000) for _ in range(n)]
arrivals = [rng.randrange(1_000_000) for _ in range(n)]
for f in (with_min, with_sort, with_heap):
    t = time.perf_counter()
    result = f(start, arrivals)
    print(f"{f.__name__}: {(time.perf_counter() - t) * 1000:.1f} ms (total {result})")
```

## A heap is a tree stored in a list

A heap arranges the items as a **binary tree**: one item at the top, called the **root**, and under each item
at most two others, its **children**. The item directly above a child is its **parent**. The tree is filled
level by level, from left to right, with no gaps.

A heap has one rule, the **heap rule**: **every parent is less than or equal to its children.**

The tree is not built out of separate objects. It lives in a plain list, written out level by level, and
arithmetic on the index says who is whose child:

```text
        the tree                      the same heap as a list

            1                         index:   0   1   2   3   4   5
          /   \                       heap = [ 1,  3,  2,  7,  4,  5 ]
        3       2
       / \     /                      children of index i:   2*i + 1  and  2*i + 2
      7   4   5                       parent of index i:     (i - 1) // 2
```

Check the arithmetic on the picture. The children of index 1 (value 3) are at indices 3 and 4 (values 7 and 4).
The parent of index 5 (value 5) is at index (5 - 1) // 2 = 2 (value 2).

**What the rule gives you.** Walk up from any item and the values can only get smaller or stay equal. So the
smallest item is at the root: `heap[0]` is always the smallest, and reading it is O(1).

**What the rule does not give you.** It compares a parent with its own children and with nothing else. It says
nothing about left against right: 3 comes before 2 in the list above. It says nothing about items in different
branches. So **a heap is not a sorted list**, and only `heap[0]` is in a known place. A sorted list does obey
the heap rule, but most heaps are not sorted.

::: quiz
`heap` is a list of six different numbers that `heapq` has arranged as a heap. Which statement is guaranteed to
be true?

- [ ] The list is in ascending order, so `heap[1]` is the second smallest number :: The heap rule only compares a parent with its own two children. `[1, 3, 2, 7, 4, 5]` obeys it, and its `heap[1]` is 3 while the second smallest number is 2.
- [ ] `heap[-1]` is the largest number :: The largest number has no children, so it is somewhere in the bottom part of the tree, but not always in the last slot. In `[1, 3, 2, 7, 4, 5]` the largest is 7, at index 3.
- [x] `heap[0]` is the smallest number; the rest need not be in order :: Right. Every item is at least as large as its parent, so the smallest is at the root. For the others the rule only fixes parent against child.
---
One more thing can be said. The second smallest number must have the root as its parent, so it is at index 1 or
index 2. Which of the two, the rule does not say.
:::

## Push and pop each follow one path

Both operations keep the heap rule true by moving one item along a single path between the bottom of the tree
and the root.

**`heapq.heappush(heap, x)`: add at the bottom, then sift up.** Put `x` in the next free slot, at the end of
the list. Then, as long as `x` is smaller than its parent, swap the two.

Push 0 onto `[1, 3, 2, 7, 4, 5]`:

| step | list | where the new item is |
|---|---|---|
| put 0 at the end | `[1, 3, 2, 7, 4, 5, 0]` | index 6; its parent is index 2 (value 2) |
| 0 < 2: swap | `[1, 3, 0, 7, 4, 5, 2]` | index 2; its parent is index 0 (value 1) |
| 0 < 1: swap | `[0, 3, 1, 7, 4, 5, 2]` | index 0, the root: stop |

**`heapq.heappop(heap)`: take the root, then sift down.** The root is the answer. Move the last item of the
list into the root's place. Then, as long as that item is larger than its smaller child, swap it with that
child. (The smaller child, so that the item that moves up is no larger than the other child.)

Pop from `[1, 3, 2, 7, 4, 5]`:

| step | list | where the moved item is |
|---|---|---|
| take the root, 1, and move the last item, 5, into its place | `[5, 3, 2, 7, 4]` | index 0; its children are 3 and 2, and the smaller is 2 |
| 5 > 2: swap | `[2, 3, 5, 7, 4]` | index 2; it has no children: stop |

**What they cost.** Each operation moves one item along one path, with at most one swap per level. Every level
of the tree holds twice as many items as the level above, so n items need only about log₂ n levels:

| items | levels |
|---|---|
| 7 | 3 |
| 1 000 | 10 |
| 1 000 000 | 20 |

So `heappush` and `heappop` are **O(log n)**, and reading `heap[0]` is **O(1)**.

Now step through six pushes and three pops. The view draws the heap as the plain list that it is. It asks
only about `heap[0]`, the one slot whose content the heap rule lets you know in advance.

::: trace
Before each of the first three pushes, and before each pop, decide what `heap[0]` will be afterwards. For a
pop that is the item that becomes the new root, not the item that is handed out.

```python
import heapq

heap = []
for x in [6, 4, 9, 2, 7, 3]:
    heapq.heappush(heap, x)  #? heap[0]
taken = []
while len(heap) > 3:
    smallest = heapq.heappop(heap)  #? heap[0]
    taken.append(smallest)
print(taken, heap)
```

After the six pushes the list was `[2, 4, 3, 6, 7, 9]`: not sorted, with 4 before 3, and yet `heap[0]` held the
smallest item after every line. When 2 was popped, the new smallest item, 3, came up from index 2, not from
index 1. The three pops handed out the items in ascending order: 2, 3, 4.
:::

::: quiz
A heap holds one million numbers, and `heapq.heappush` adds one more. At most how many swaps does that one push
make?

- [ ] About 1 000 000: the later items shift to keep the list in order :: A heap is not kept in sorted order, and nothing shifts. The new item starts in the last slot and only ever swaps with its own parent.
- [x] About 20: one swap per level of the tree :: Right. The item climbs from the bottom towards the root, one level per swap, and a tree of a million items has about 20 levels.
- [ ] None: a push is `append` under another name :: A push does start by putting the item in the last slot. But if the item is smaller than its parent, the heap rule is broken and has to be repaired.
- [ ] About 500 000: half of the items, on average :: That is the cost of inserting into a sorted list. In a heap the new item only meets its own ancestors: its parent, the parent of its parent, and so on up to the root.
:::

::: predict
Trace the four pushes on paper, as a tree or as a list, and write the list that is printed.

```python
import heapq

heap = []
for x in [5, 3, 8, 1]:
    heapq.heappush(heap, x)
print(heap)
```

After 5, 3 and 8 the list is `[3, 5, 8]`: 3 was swapped with its parent 5, and 8 stayed where it was put. Then 1
goes into the last slot, index 3, whose parent is index 1 (value 5): swap. Its parent is now the root (value 3):
swap again. If you wrote `[1, 3, 5, 8]`, you sorted the list. A heap only promises that each parent is at most
its children, and 8 and 5 are in different branches, so nothing puts them in order.
:::

## The `heapq` module

You do not create a heap object in Python. A heap is a plain list, and the functions of the `heapq` module keep
it in heap order:

| call | what it does | cost |
|---|---|---|
| `heapq.heapify(items)` | rearranges a list into a heap, in place; returns `None` | O(n) |
| `heapq.heappush(heap, x)` | adds `x` | O(log n) |
| `heapq.heappop(heap)` | removes and returns the smallest item | O(log n) |
| `heap[0]` | the smallest item, without removing it | O(1) |

`heapify` costs O(n), which is less than the O(n log n) that n pushes can cost. It works from the bottom of the
tree upwards, and most of the items are near the bottom, where there is little distance to fall.

Two warnings. `heappop` on an empty list raises `IndexError`, so check `if heap:` first. And change a heap only
through these functions: `heap.append(x)` or `heap[0] = x` can break the heap rule, and `heapq` will not notice.

When all you want is the k smallest or the k largest items of a collection, `heapq.nsmallest(k, items)` and
`heapq.nlargest(k, items)` return them as a list, smallest first and largest first respectively.

Using a heap has three parts:

1. **Build the heap.** `heapify` a list you already have, or start from an empty list.
2. **Take the smallest.** `heappop`, after checking that the heap is not empty.
3. **Push what arrives.** `heappush` every new item, including the items that your own loop produces.

A worked example. *Ropes of the given lengths have to be tied into one long rope. Tying two ropes costs the sum
of their two lengths and leaves one rope of that length. Always tie the two shortest ropes. Return the total
cost.* (That order gives the lowest possible total, which is why the rule is stated this way.)

The tied rope is a new item that arrives between two "take the smallest" steps. That is the need from the start
of this lesson.

Run it. Then try `[9, 7, 5, 3, 1, 8]` and read the lists that are printed: several of them are not in sorted
order, yet the first item is always the smallest.

```python run
import heapq

def tying_cost(lengths):
    heap = list(lengths)
    heapq.heapify(heap)                    # 1. build the heap
    total = 0
    while len(heap) > 1:
        a = heapq.heappop(heap)            # 2. take the smallest ...
        b = heapq.heappop(heap)            #    ... and the smallest of the rest
        total += a + b
        heapq.heappush(heap, a + b)        # 3. push what arrives: the new rope
        print(f"tied {a} and {b}, cost {a + b}; the heap is now {heap}")
    return total

print(tying_cost([4, 3, 2, 6]))
```

| round | the two shortest | cost | total so far | lengths left |
|---|---|---|---|---|
| 1 | 2 and 3 | 5 | 5 | 4, 5, 6 |
| 2 | 4 and 5 | 9 | 14 | 6, 9 |
| 3 | 6 and 9 | 15 | 29 | 15 |

With n ropes there are n - 1 rounds, each with three heap operations of O(log n): **O(n log n)** time. The heap
is the only extra memory: O(n).

## The largest first: push negated values

The `heapq` functions above always put the smallest item at the root. When you need the largest first (a
**max-heap**), store every number negated. The largest number then becomes the smallest one in the heap. Negate
again when you take a value out.

```python
import heapq

scores = [4, 9, 2, 7]
heap = [-x for x in scores]      # negate on the way in
heapq.heapify(heap)
best = -heapq.heappop(heap)      # negate on the way out: best is 9
```

(Python 3.14 adds max-heap versions of these functions, such as `heapq.heappush_max`. The gym runs Python 3.12,
and the negation idiom works in every version.)

::: predict
What does this print? Mind the signs.

```python
import heapq

heap = []
for x in [4, 9, 2, 7]:
    heapq.heappush(heap, -x)
first = -heapq.heappop(heap)
print(first, heap[0], -heap[0])
```

The heap holds -4, -9, -2 and -7. The smallest of those is -9, so the pop returns -9 and `first` is 9. The new
root is -7: the heap still stores negated values, and it is your job to negate whatever you read from it. One
forgotten minus sign is the usual bug.
:::

## A priority and an item: push tuples

Often the thing you want back is not a number: a job name with a priority, or a town with a distance. Push a
tuple with the number first, `(priority, item)`. Python compares tuples element by element: the first elements
decide, and only when they are equal does it look at the second elements.

```python
print((1, "write") < (2, "call"))   # True: 1 < 2 decides, the names are not compared
print((2, "plan") < (2, "send"))    # True: a tie on 2, so "plan" < "send" decides
```

So a heap of `(priority, item)` tuples gives you the smallest priority first, and a tie between priorities is
settled by comparing the items themselves. That has two consequences:

- Ties do not come out in the order they went in. A heap does not remember who arrived first.
- If two items cannot be compared (two dicts, for example), a tie raises `TypeError`.

The standard cure for both is a third element in the middle that is different for every entry and grows with
time, a running count: `(priority, count, item)`. A tie on priority is then settled by the count, so by order of
arrival, and the items themselves are never compared.

::: predict
What does this print?

```python
import heapq

heap = []
for job in [(2, "send"), (1, "write"), (2, "plan"), (1, "call")]:
    heapq.heappush(heap, job)
print([heapq.heappop(heap)[1] for _ in range(4)])
```

Tuples are compared element by element. The two jobs with priority 1 come out first, and between them the tie
is settled by the second element: `"call" < "write"`. The same happens for priority 2: `"plan"` before `"send"`.
If you expected `['write', 'call', 'send', 'plan']`, you assumed that ties leave in order of arrival. A heap does
not keep that order unless you put a running count into the tuple.
:::

## Top k: a heap that never grows past k items

Here is one more use, in outline only, because you will write it in the gym. To find the k largest of n items
you do not need all n in order. Keep a heap of only the k best items seen so far, arranged so that its root is
the weakest of those k. Each new item is compared with the root: if it is better, it takes the root's place,
and otherwise it is thrown away. The heap never holds more than k items, so each step costs O(log k). The total
is **O(n log k)** time and **O(k)** memory, against O(n log n) time and O(n) memory for sorting everything.

## What it costs

| operation | cost |
|---|---|
| read the smallest, `heap[0]` | O(1) |
| `heappush`, `heappop` | O(log n) each |
| `heapify` a list of n items | O(n) |
| n items pushed and popped | O(n log n) |
| is `x` in the heap? | O(n): a heap only knows where its smallest item is |

A heap needs no memory beyond the list itself. In an interview, say: "a heap gives me the smallest item in O(1)
and push and pop in O(log n), so n items through the heap cost O(n log n)."

::: note Coming from Java or C++
`heapq` does the job of `PriorityQueue` in Java and `std::priority_queue` in C++, with three differences. It is
a set of functions on a plain list, not a class. It puts the smallest item first, as Java does, while C++ puts
the largest first by default. And it takes no comparator: to order by something else, push tuples with the key
in front, and negate a number to turn its order round.
:::

## Your turn

::: arrange
There are several piles of sweets. `k` times, someone takes the largest pile and eats half of it, rounded
down. Build the function that returns how many sweets are left. It needs a max-heap, so every pile is stored
negated.

```python
import heapq

def sweets_left(piles, k):
    heap = [-p for p in piles]
    heapq.heapify(heap)
    for _ in range(k):
        biggest = -heapq.heappop(heap)
        heapq.heappush(heap, -(biggest - biggest // 2))
    return -sum(heap)

print(sweets_left([9, 4, 6], 3))
```
:::

::: exercise lpy09 complete
A max-heap in a loop. The heap is built for you. Fill in the two missing parts: taking the two largest values,
and pushing what is left.
:::

::: exercise lpy10 write
Now a heap of tuples on your own. Decide first which element decides the order, and what settles a tie.
:::

::: explain
A program must remove the smallest of its items again and again, and new items keep arriving in between. Why
is a heap a better fit than keeping a list sorted by calling `sort()` after every arrival? And when is sorting
the better tool?
---
A heap repairs itself along one path of its tree, so adding an item and removing the smallest each cost
O(log n). Sorting after every arrival has to look at every item each time, which is at least O(n) per arrival
and O(n²) over n arrivals. If all the items are known at the start and nothing arrives later, sorting once
(O(n log n)) and reading the list in order is the simpler choice and costs the same.
:::

## How to recognise it

Reach for a heap when a problem keeps asking for the smallest or largest item of a collection that changes
between the questions. The signals are "the k largest", "the next one by time", "the most urgent", "the cheapest
so far", and any loop that takes the best item and puts something new back.

A heap is the wrong tool when the items are all known and you want them in order once: sort them. It is also
the wrong tool when you need the smallest of a list only once (`min` is O(n) and enough), or when you need to
find or remove an item that is not the smallest. And if items leave in order of arrival, not by value, that is
a queue.

Next, use it under the clock in the gym: py05 asks for the k smallest items and for merging sorted streams,
both with `heapq`.
