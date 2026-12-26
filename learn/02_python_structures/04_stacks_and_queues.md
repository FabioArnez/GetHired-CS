+++
id = "pyds4"
title = "Stacks and queues: who leaves first"
minutes = 35
tier = "core"
requires = ["pyds1"]
leads_to = ["py12", "alg19"]
summary = "Choose newest-first (a stack, in a list) or oldest-first (a queue, in a deque), and keep every step O(1)."
+++

**After this lesson you can** tell whether a problem needs the newest item first (a stack) or the oldest item
first (a queue), and pick the Python structure that does it in O(1) per step: a list for a stack,
`collections.deque` for a queue.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this and work out what it prints.

```python
items = []
for x in [1, 2, 3]:
    items.append(x)
a = items.pop()
b = items.pop(0)
print(a, b, items)
```

`pop()` takes the item at the right end, which is the one added last: 3. `pop(0)` takes the item at index 0,
which is the one added first: 1. Only 2 is left. The two calls answer the same question, "who leaves next?", in
opposite ways: `pop()` gives the newest item, as a stack does, and `pop(0)` gives the oldest, as a queue does.
:::

## Two rules for who leaves first

Many programs keep a collection of things that wait: letters typed, jobs to run, pages to visit. Items arrive
one at a time, and one at a time they leave. The question is always which one leaves next. Two answers cover
almost every case.

A **stack** is **last in, first out**: the newest item leaves first. Think of a pile of plates. You put a plate
on top, and you take the top plate. Adding is called **push**, removing is called **pop**, and looking at the top
item without removing it is called **peek**.

```text
A stack: push and pop both happen at the top.

        push 3                pop, which returns 3

        | 3 |  <- top
        | 2 |                 | 2 |  <- top
        | 1 |                 | 1 |
        +---+                 +---+
```

A **queue** is **first in, first out**: the oldest item leaves first. Think of the line at a counter. People
join at the back and are served from the front.

```text
A queue: join at the back, leave from the front.

                 front             back
    leave  <--   [ 1 ]  [ 2 ]  [ 3 ]   <--  join
```

Here are the same six operations on a stack and on a queue, one row per operation. Only the "remove" rows
differ.

| operation | stack returns | stack afterwards (top on the right) | queue returns | queue afterwards (front on the left) |
|---|---|---|---|---|
| add 1 | | 1 | | 1 |
| add 2 | | 1 2 | | 1 2 |
| add 3 | | 1 2 3 | | 1 2 3 |
| remove | 3 | 1 2 | 1 | 2 3 |
| add 4 | | 1 2 4 | | 2 3 4 |
| remove | 4 | 1 2 | 2 | 3 4 |

::: quiz
The letters A, B, C, D are added, in that order, to an empty stack and to an empty queue. Then two items are
removed from each. Which items are left?

- [ ] Stack: C, D. Queue: A, B. :: This has the two rules the wrong way round. A stack gives up its newest items first, so D and C are the ones that leave it.
- [x] Stack: A, B. Queue: C, D. :: Right. The stack loses its newest items (D, then C). The queue loses its oldest (A, then B).
- [ ] A, B are left in both :: That is true of the stack. A queue serves from the front, where the oldest items are, so A and B are the first to leave it.
- [ ] C, D are left in both :: That is true of the queue. A stack removes from the top, where the newest items are, so D and C are the first to leave it.
:::

## A list is a good stack

A reminder from the list lesson: a Python list is a row of slots, and adding or removing at its right end
touches only that end. So let the right end of a list be the top of the stack.

| stack operation | Python | cost |
|---|---|---|
| push | `stack.append(x)` | O(1) |
| pop | `stack.pop()` | O(1) |
| peek | `stack[-1]` | O(1) |
| is it empty? | `if not stack:` | O(1) |

Python has no separate stack type, and it does not need one. One thing to watch: `stack.pop()` and `stack[-1]`
raise `IndexError` on an empty list, so check first. An empty list counts as false in an `if`.

Every use of a stack or a queue has the same four parts. Learn the parts, not one particular program.

1. **Decide who leaves first.** The newest item: a stack. The oldest item: a queue.
2. **Check before you take.** Taking from an empty stack or queue raises an error.
3. **Take from the cheap end.** For a stack in a list, that is `pop()` at the right end.
4. **Put new items in at the right end.** `append`.

A worked example. *`keys` is a string of keys pressed in a text box. The key `<` is backspace: it deletes the
most recent character that is still there, and does nothing if the box is empty. Return the text in the box.*

Backspace removes the newest character first. That answers part 1: a stack.

```python
def text_after(keys):
    stack = []                  # 1. the newest character leaves first: a stack
    for ch in keys:
        if ch == "<":
            if stack:           # 2. check before you take
                stack.pop()     # 3. take from the cheap end
        else:
            stack.append(ch)    # 4. new items go in at the right end
    return "".join(stack)       # glue the characters into one string
```

Here it is on `"ab<cd<<e"`, one row per key:

| key | action | stack afterwards (top on the right) |
|---|---|---|
| `a` | push | a |
| `b` | push | a b |
| `<` | pop | a |
| `c` | push | a c |
| `d` | push | a c d |
| `<` | pop | a c |
| `<` | pop | a |
| `e` | push | a e |

The function returns `"ae"`. Each key costs one O(1) operation, so n keys cost O(n).

Now step through the same function on other keys. One line is different: line 6 gives the popped character a
name, `gone`, so that the view can ask which character each backspace removes.

::: trace stack=stack
The cell labelled "top" is the only one that a backspace can reach. There are four backspaces in these keys,
and one of them finds the box empty.

```python
def text_after(keys):
    stack = []
    for ch in keys:
        if ch == "<":
            if stack:
                gone = stack.pop()  #? gone
        else:
            stack.append(ch)
    return "".join(stack)

print(text_after("to<<<be<y"))
```

The first two backspaces removed `o` and then `t`: the newest character that was still there, each time. The
third found an empty stack, and the check on line 5 kept it from calling `pop()`. The fourth removed `e`.
:::

::: predict
Trace this on paper, writing the stack after each round of the loop. `stack[-1]` reads the top item without
removing it.

```python
stack = []
for x in [4, 8, 2, 6, 5]:
    if stack and x < stack[-1]:
        stack.pop()
    stack.append(x)
print(stack)
```

4 and 8 are pushed. 2 is smaller than the top (8), so 8 is popped and 2 is pushed: `[4, 2]`. 6 is not smaller
than 2, so it is pushed. 5 is smaller than 6, so 6 is popped and 5 is pushed. Only the top is ever compared:
5 is not checked against 2 or 4. The test `stack and ...` comes first so that `stack[-1]` is never read on an
empty list.
:::

## A list is a bad queue

A queue adds at one end and removes at the other. With a list you can write that as `append(x)` and `pop(0)`,
and it gives the right answers. Its cost is the problem. A reminder from the list lesson: `pop(0)` removes the
first slot, and then every other item moves one slot to the left. That is O(n) for each item served.

Serve a whole line of n items this way and the moves add up to about n²/2:

| items in the line | slots moved to serve them all with `pop(0)` |
|---|---|
| 1 000 | about 500 000 |
| 100 000 | about 5 000 000 000 |

Run it. Then change `40_000` to `80_000` and run again: the list version takes about four times as long, the
deque version about twice.

```python run
import time
from collections import deque

def serve_all_list(n):
    line = list(range(n))
    while line:
        line.pop(0)        # every remaining item moves one slot to the left

def serve_all_deque(n):
    line = deque(range(n))
    while line:
        line.popleft()     # nothing moves

n = 40_000
for f in (serve_all_list, serve_all_deque):
    start = time.perf_counter()
    f(n)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms")
```

::: quiz
What is the time complexity of this function for a list of n items?

```python
def serve_all(line):
    served = []
    while line:
        served.append(line.pop(0))
    return served
```

- [ ] O(n): one loop, and `pop` is O(1) :: `pop()` with no argument is O(1). `pop(0)` removes the first slot. What has to happen to all the other items then?
- [ ] O(n): the list shrinks, so the later pops are cheap and it averages out :: The list does shrink, but its average length over the whole run is n/2. An average pop still moves about n/2 items.
- [x] O(n²): each `pop(0)` shifts every remaining item :: Right. The loop runs n times, and each `pop(0)` moves all the items still in the list one slot to the left: n - 1 moves, then n - 2, and so on, about n²/2 in total.
- [ ] O(n log n): the list gets smaller on every round :: A log appears when the input is halved on every round. This list loses one item per round, so there are n rounds. Count the items that move in each.
:::

## A deque is cheap at both ends

`collections.deque` (say "deck", short for double-ended queue) is built for this. It is not one row of slots
but a chain of small blocks, and Python keeps hold of both ends of the chain. Adding or removing at either end
touches only the block at that end, so nothing shifts.

| operation | right end | left end |
|---|---|---|
| add | `d.append(x)` | `d.appendleft(x)` |
| remove and return | `d.pop()` | `d.popleft()` |
| peek | `d[-1]` | `d[0]` |

All six are O(1). `len(d)` and `if d:` work as they do for a list, and `popleft()` or `pop()` on an empty deque
raises `IndexError`.

The four parts again, now for a queue. *A help desk handles a list of `events` in order. A name means that this
person joins the line. `None` means that the desk is free and serves whoever has waited longest. Return the
names in the order served.*

```python
from collections import deque

def served_order(events):
    queue = deque()                              # 1. the oldest leaves first: a queue
    served = []
    for event in events:
        if event is None:
            if queue:                            # 2. check before you take
                served.append(queue.popleft())   # 3. take from the cheap end
        else:
            queue.append(event)                  # 4. new items go in at the right end
    return served
```

On `["ann", "bob", None, "cy", None, None, None]`:

| event | action | queue afterwards (front on the left) | served so far |
|---|---|---|---|
| `"ann"` | join | ann | |
| `"bob"` | join | ann bob | |
| `None` | serve | bob | ann |
| `"cy"` | join | bob cy | ann |
| `None` | serve | cy | ann bob |
| `None` | serve | | ann bob cy |
| `None` | nobody is waiting | | ann bob cy |

Now step through the same function on another list of events. One line of it is split in two here: line 9
gives the person who leaves the queue a name, `who`, so that the view can ask who is served next.

::: trace queue=queue
New names join at the cell labelled "back", and the desk serves the cell labelled "front". Before each
`popleft()` the view asks who is served.

```python
from collections import deque

def served_order(events):
    queue = deque()
    served = []
    for event in events:
        if event is None:
            if queue:
                who = queue.popleft()  #? who
                served.append(who)
        else:
            queue.append(event)
    return served

print(served_order(["ed", "jo", None, "kim", None, None, None]))
```

The people were served in the order in which they joined: `ed`, `jo`, `kim`. When `kim` joined, `jo` was
already waiting, so `jo` was served first. The last `None` found the queue empty and served nobody.
:::

The price of a deque is in the middle. To reach `d[i]` far from both ends, Python has to walk along the chain
block by block, so indexing the middle of a deque is O(n). A list does it in O(1). A deque cannot be sliced
either: `d[1:3]` raises `TypeError`.

| operation | list | deque |
|---|---|---|
| add or remove at the right end | O(1) | O(1) |
| add or remove at the left end | O(n) | O(1) |
| read the item at index `i` | O(1) | O(1) at the two ends, O(n) in the middle |

::: quiz
A program stores a million readings and keeps asking for the reading at a position chosen at random,
`readings[i]`. It never adds or removes anything at the front. Which structure should hold the readings?

- [x] A list :: Right. A list reaches any index in one step. A deque has to walk from the nearer end to reach a position in the middle, which is O(n).
- [ ] A deque, because it is at least as fast as a list at everything :: A deque is faster at one thing only: adding and removing at the left end. Think about how it would reach index 500 000.
- [ ] Either one: indexing is O(1) in both :: That holds for a list. In a deque only the two ends are O(1). A position in the middle is reached by walking along the chain of blocks.
:::

### A deque with `maxlen` keeps the last k items

Give a deque a maximum length, `deque(maxlen=k)`, and it becomes a window onto the most recent items. Once it
holds k items, every `append` on the right also drops the oldest item on the left, in O(1), without any code
from you.

::: predict
What does this print?

```python
from collections import deque

recent = deque(maxlen=3)
for x in [5, 6, 7, 8, 9]:
    recent.append(x)
print(list(recent), recent[0])
```

The deque never holds more than three items. Appending 8 pushes out 5, the oldest, and appending 9 pushes out 6.
What is left is the last three items in arrival order, and `recent[0]` is the oldest of them. No error is raised
when the deque is full: the oldest item is dropped silently.
:::

## What it costs, and what each is for

- **A stack in a list:** push, pop and peek are O(1) each. (Now and then `append` has to move the whole list to
  a larger piece of memory, but averaged over many appends it is still O(1) each.)
- **A queue in a deque:** joining and serving are O(1) each.
- **Space:** O(n) for n waiting items, in both.

In an interview, say the choice aloud: "I will use a deque as the queue, because `pop(0)` on a list is O(n)."

What each is for, in one line:

- **Stack:** undo, matching brackets, and anything else where you must come back to the most recent unfinished
  thing.
- **Queue:** handling things in the order they arrived. Later in the course it drives breadth-first search,
  which visits places in order of their distance from the start.

::: note Coming from Java or C++
There is no `Stack` class to import in Python: a plain list is the stack, used like `ArrayDeque` as a stack in
Java or like `std::vector` with `push_back` and `pop_back`. `collections.deque` plays the part of Java's
`ArrayDeque` or C++'s `std::deque`. Unlike `std::deque`, it takes O(n) to read an item in its middle. Python
also has a `queue.Queue` class, but it is made for passing work between threads and takes a lock on every call.
In an interview, use `collections.deque`.
:::

## Your turn

::: arrange
Players sit in a circle, and the player at the front of the deque holds a ball. The ball is passed `k` times;
each pass sends the front player to the back. Then the player who holds the ball is out. Build the function
that returns the last player left.

```python
from collections import deque

def last_one(names, k):
    circle = deque(names)
    while len(circle) > 1:
        for _ in range(k):
            circle.append(circle.popleft())
        circle.popleft()
    return circle[0]

print(last_one(["a", "b", "c", "d"], 2))
```
:::

::: exercise lpy07 complete
A stack this time. The loop is written for you. Fill in the three missing parts: the peek, the pop and the push.
:::

::: exercise lpy08 write
Now a queue on your own. Decide first what each waiting item has to carry with it, and pick the structure whose
front is cheap.
:::

::: explain
A queue can be written with a list, using `append(x)` and `pop(0)`, or with a `collections.deque`, using
`append(x)` and `popleft()`. Both give the same answers. Why is the deque the right choice for a long queue? Say
what each version costs.
---
`pop(0)` on a list removes the first slot and then moves every remaining item one place to the left, so each
item served costs O(n), and serving n items costs O(n²). A deque keeps hold of both of its ends, so `popleft()`
moves nothing: O(1) per item and O(n) for the whole line. A list is still the right choice for a stack, because
`append` and `pop()` both work at its right end.
:::

## How to recognise it

Ask who leaves first. If the answer is "the most recent one", use a stack: the signals are "undo", "go back",
"nested", "matching" and "the last one that is still open". If the answer is "the one that has waited longest",
use a queue: the signals are "in order of arrival", "first come, first served", "take turns" and "the last k
items".

Neither applies when the item that leaves next is chosen by its value, such as the smallest or the most urgent.
That needs a heap, which is the next lesson. And if you need to read positions in the middle, stay with a list.

Next, use both in the gym: alg19 is the classic stack question, and py12 builds two small streaming classes on
a deque.
