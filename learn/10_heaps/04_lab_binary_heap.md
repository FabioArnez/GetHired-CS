+++
id = "lab4"
title = "Lab: build a binary heap"
minutes = 60
kind = "lab"
tier = "core"
requires = ["heap1", "lab1"]
leads_to = ["alg47"]
summary = "Write push, pop, heapify and replace of a min-heap on a plain list, and check your own code against the costs you learned."
+++

**After this lab you can** write a min-heap from nothing on a plain list: push, pop, a bottom-up `heapify` and
a `replace`, each with the cost that `heapq` promises.

## What you will build, and why

In the first lesson of this module you performed a push and a pop by hand, and read that `heapify` is O(n). So
far `heapq` did the work. In this lab you write it yourself: a class `MinHeap` that keeps its items in a list
and always knows the smallest one.

There are two reasons to do this once. Interviewers ask for it directly ("implement a priority queue", "how
does `heapify` work, and why is it O(n)?"). And the two rules of a heap are easy to recite and surprisingly
easy to break in code: the right child that does not exist, the heap of one item, the loop that runs in the
wrong direction. The tests of this lab check both rules on your list after every call, and they count
comparisons, so a method that is correct but too slow fails as well.

This is how the finished class is used:

```text
h = MinHeap()
h.push(5)
h.push(3)
h.push(8)
h.push(1)
h.peek()           ->  1        the smallest item; it stays in the heap
h.pop()            ->  1        the smallest item; it leaves the heap
h.pop()            ->  3
len(h)             ->  2
h.replace(9)       ->  5        5 goes out and 9 goes in, in one move
h.peek()           ->  8

h = MinHeap([9, 4, 7, 1, 2, 6, 3])        a heap of 7 items, built by heapify in O(n)
h.pop()            ->  1
```

`MinHeap` is a class with fields and methods. The section "A class in five minutes" of the lab on the dynamic
array has the reminders. As in every lab, the lesson shows no finished code: you get the design, the rules,
two operations to do by hand, and tests for each of the four steps.

## The design: one list, two rules

The whole heap is one field, the list `self.items`, and `__init__` is given to you so that this name is fixed.
The list is a binary tree written level by level:

```text
a MinHeap that holds six items                  items = [1, 3, 2, 7, 4, 5]

index:     0   1   2   3   4   5                          1             index 0
         +---+---+---+---+---+---+                      /   \
items:   | 1 | 3 | 2 | 7 | 4 | 5 |                     3     2          indices 1 and 2
         +---+---+---+---+---+---+                    / \   /
                                                     7   4 5            indices 3, 4 and 5

children of index i:   2 * i + 1  and  2 * i + 2        (only if that index is inside the list)
parent of index i:     (i - 1) // 2                     (index 0 has no parent)
```

The two rules from the first lesson are the invariants of the class: true before every call, and true again
after it.

1. **The shape rule.** The list has no gaps: every level of the tree is full, except possibly the last one,
   which is filled from the left.
2. **The order rule.** No item is smaller than its parent. So the smallest item is at index 0.

On `self.items` you may use indexing, `len`, `append(x)` and `pop()` without an argument. Both work at the end
of the list, where they are O(1), as you saw in your own dynamic array. That restriction is also what keeps
rule 1 for you: a list that only grows and shrinks at its end never has a gap. So all of your work goes into
rule 2. `heapq`, `sort`, `sorted`, `min`, `insert` and `pop(0)` are off limits.

## Two helpers carry every method

Every method changes the list in one place and then repairs the order rule along one path. The repair is one
of two loops, and the file asks you to write each of them once, as a helper method:

- **Sift up from index i.** While the item has a parent and is smaller than that parent, swap the two and go on
  from the parent's index.
- **Sift down from index i.** While the item has at least one child and is larger than its smaller child, swap
  it with that child and go on from the child's index.

Three places where these loops go wrong:

- **The right child may not exist.** When the left child is the last item of the list, there is no right child,
  and "the smaller child" is the left one. Test the index before you read the item.
- **Index 0 has no parent.** For index 0 the parent formula gives -1, and Python reads `items[-1]` as the last
  item without any error. Sift up must stop at index 0 by its own test.
- **A heap of one item.** A pop takes the last item off the list to move it to the top. If the list is empty
  after that, the item you took off was the root itself, and there is no index 0 to write to.

With the helpers, three of the methods are short:

- `peek()` reads index 0. It makes no comparison at all.
- `push(x)` appends x and sifts it up from the last index.
- `pop()` remembers the item at index 0, takes the last item off the list, writes it at index 0 and sifts it
  down from there. It returns the item it remembered.

`peek`, `pop` and `replace` raise `IndexError` on an empty heap.

## `heapify`: from the last parent back to the root

`heapify` receives a list in any order and has to make both rules true. The shape rule holds already, because
a list has no gaps. For the order rule there is a plan that costs O(n) where n pushes cost O(n log n).

Look at the tree from the bottom. An item without children is a heap of one item, and nothing needs to be
done to it. Now take the **last item that has a child**. It is the parent of the last item of the list, so the
parent formula gives you its index. Under it there are only items without children, so one sift down turns this
small subtree into a heap. Then go back through the list one index at a time, to index 0, and sift down each
item in turn.

```text
items = [9, 4, 3, 5, 2, 6, 7, 1]            8 items: indices 4 to 7 have no child

                9                index 0     sifted down last
              /   \
            4       3            indices 1, 2
           / \     / \
          5   2   6   7          index 3 is the last item that has a child: start here
         /
        1                        order of the sift downs: index 3, then 2, then 1, then 0
```

The direction is what makes this correct. Sift down only repairs a tree whose two subtrees are heaps already.
The children of index i have larger indices than i, so when the loop arrives at i, going backwards, both
subtrees under it are finished. Do it on the list of the drawing.

::: hand show=h heap=h
Turn this list into a min-heap from the bottom up. Take the items that have at least one child in this order:
index 3, then index 2, then index 1, then index 0. Sift each of them down: if the item is larger than its
smaller child, click the two cells that swap, the item and that child, and follow the same item further down
until neither child is smaller than it or it has no child. An item that is not larger than any of its children
needs no click: go on to the index before it. The children of index i are at indices 2 * i + 1 and 2 * i + 2,
the nodes directly under it in the tree, and index 3 has one child only. You may click in the list or in the
tree. Press Done when the item that started at index 0 has come to rest.

```python
h = [9, 4, 3, 5, 2, 6, 7, 1]
n = len(h)
for start in range(n // 2 - 1, -1, -1):
    i = start
    while 2 * i + 1 < n:
        c = 2 * i + 1
        if c + 1 < n and h[c + 1] < h[c]:
            c = c + 1
        if h[i] <= h[c]:
            break
        h[i], h[c] = h[c], h[i]  #! swap h[i], h[c]
        i = c
```

Four swaps for eight items. Index 3: the 5 swapped with its only child, the 1. Index 2: the 3 was smaller than
both of its children and stayed. Index 1: the 4 swapped with the 1 and then stopped above the 5. Index 0: the 9
sank two levels, past the 1 and the 2. The 1 rose from the bottom to the top, one level in each of the three
rounds that reached it, because each round found a finished heap below it. Half of the items, the four without
children, were never the start of a sift down.
:::

## `replace`: out at the top, in at the top

`replace(x)` removes the smallest item and adds x, and the heap has the same size before and after. A pop
followed by a push would do it with two repairs, one path down and one path up. There is a shorter way: the
smallest item leaves a hole at index 0, and x is an item that needs a place. Write x into the hole and sift it
down. That is one repair, and the list never changes its length. It is what `heapq.heapreplace` does.

The item that comes out is the old smallest item, whatever x is. If x is smaller than everything in the heap,
it stays at index 0, and the method still returns the item that was there before.

::: hand show=h heap=h mark=h[i]
`replace(12)` on a min-heap of ten items. The smallest item, a 1, has been taken out, and the 12 has been
written in its place at index 0, marked `i`. Sift the 12 down: as long as it is larger than the smaller of its
children, click the two cells that swap, the 12 and that smaller child. The children of index `i` are at
indices `2 * i + 1` and `2 * i + 2`, the nodes directly under it in the tree. You may click in the list or in
the tree. Press Done when neither child is smaller than the 12, or when it has no child.

```python
h = [1, 2, 3, 7, 4, 9, 8, 10, 11, 6]
x = 12
top = h[0]
h[0] = x
i = 0
while 2 * i + 1 < len(h):
    c = 2 * i + 1
    if c + 1 < len(h) and h[c + 1] < h[c]:
        c = c + 1
    if h[i] <= h[c]:
        break
    h[i], h[c] = h[c], h[i]  #! swap h[i], h[c]
    i = c
```

Three swaps on one path: with the 2 on the left, then with the 4, which was the smaller child on the right,
then with the 6, an only child. The list had ten items the whole time. A pop followed by a push would have
moved the last item, the 6, to the top and sifted it down, and would then have appended the 12 and sifted it
up: two paths where one is enough.
:::

## Build it

::: exercise llab04 build
Open the file and read its docstring: it states every method, what it returns, what it costs and what you may
use on the list. Then work through the four steps in order, and run the tests after each one. The tests read
`self.items` after every call and check both rules, and they count comparisons to check the costs.
:::

## What it costs, and why it is built this way

::: predict
The list `h` is a min-heap: the children of index i are at indices 2 * i + 1 and 2 * i + 2, and no item is
smaller than its parent. A programmer removes the smallest item with `h.pop(0)`, which takes out index 0 and
moves every other item one slot to the left. What does this print?

```python
h = [1, 5, 2, 6, 7, 3]
h.pop(0)
print(h)
print(h[0] <= h[1], h[0] <= h[2])
```

Every item moved one slot to the left, and so every item got a new parent: the 2 is now a child of the 5, and
the order rule is broken at the top. The move also cost O(n). A heap's pop takes away the one slot that can go
without anything else moving, the last one, and puts its item into the hole at the top. The order is then
repaired along a single path.
:::

::: quiz
A bottom-up `heapify` sifts down every item that has a child, starting with the last such item and going
backwards to index 0. Someone runs the same sift downs forwards, from index 0 to the last item that has a
child. On `[5, 4, 3, 2, 1]` that gives `[3, 1, 5, 2, 4]`, which is not a heap. Why does the direction matter?

- [ ] It does not matter for the result: going backwards only saves swaps :: Check the list from the question: the 3 at index 0 is the parent of the 1 at index 1. Something went wrong, and no swap was saved.
- [x] A sift down is only right when both subtrees under the item are heaps already, and only the backward order makes sure of that :: Right. The children of index i have larger indices, so going backwards they are finished first. Going forwards, the 5 sinks into subtrees that are still in disorder, and the 1 can then rise by one level only: nothing ever looks at index 0 again.
- [ ] The items without children have to be sifted down first, and the forward order skips them :: Both orders skip them, and rightly so: an item without children has nowhere to sink. The difference is in the order of the items that do have children.
- [ ] Going forwards breaks the shape rule, because the swaps leave gaps in the list :: A swap exchanges two values and leaves every slot filled. The shape cannot change. Look at which parent and child are out of order in the result.
:::

::: predict
A heap of 15 items is a full tree of 4 levels: 1, 2, 4 and 8 items. Built from the bottom up, an item can sink
as far as the bottom level. Built with 15 pushes, an item can climb as far as the root. This program adds up
those longest ways for all items. What does it print?

```python
levels = 4
sink = 0
climb = 0
for level in range(levels):
    count = 2 ** level                      # level 0 is the root, level 3 the bottom
    sink += count * (levels - 1 - level)    # the levels below this one
    climb += count * level                  # the levels above this one
print(sink, climb)
```

Sinking: 1 × 3 + 2 × 2 + 4 × 1 + 8 × 0 = 11. Climbing: 1 × 0 + 2 × 1 + 4 × 2 + 8 × 3 = 34. From the bottom up,
the many items of the lower levels have almost nowhere to go, and the total stays below the number of items.
With pushes the same items have the longest way. For 1023 items the two sums are 1013 and 8194: O(n) against
O(n log n).
:::

::: explain
A min-heap is kept in a list of n items. Give the cost of each of these, with the reason in a few words: reading
the smallest item, a push, a pop, replacing the smallest item by a new one, and turning an unordered list of n
items into a heap.
---
Reading the smallest item is O(1): it is at index 0. A push is O(log n): the new item is appended and climbs
along one path towards the root, at most one swap per level, and a tree of n items in this shape has about
log₂ n levels. A pop is O(log n): the last item moves to the top and sinks along one path. Replacing the
smallest item is O(log n) too: the new item is written at the top and sinks along one path, which is one
repair where a pop and a push would make two. Building a heap bottom-up is O(n): half of the items have no
child and are not touched, a quarter can sink one level, an eighth two levels, and all of that adds up to
fewer than n swaps. Building it with n pushes is O(n log n) in the worst case.
:::

::: note What Python's `heapq` does differently
`heapq` is a set of functions that work on a list of yours (`heapq.heappush(heap, x)`), not a class that owns
the list. Its `heapify` is the same backward loop as yours, and `heapq.heapreplace` is your `replace`. Its
`heappop` takes a short cut that saves comparisons: the moved item is not compared on the way down. The smaller
child rises at every level until a leaf is reached, and only then is the moved item sifted up from there.
`heapq.heappushpop` is the other order, push first and then pop, so it can hand the new item straight back.
:::

## What you have now

You have written every operation that the heap lessons of this module use, and your tests checked the two
rules after each call. When an interviewer asks what `heappush` costs or why `heapify` is linear, you can
describe the path your own loop takes. In solutions, go on using `heapq`: it is the same structure, written in
C and already tested.
