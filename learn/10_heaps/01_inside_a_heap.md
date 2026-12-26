+++
id = "heap1"
title = "Inside a heap: a tree kept in a list"
minutes = 45
tier = "core"
requires = ["pyds5", "tree1"]
leads_to = []
summary = "Perform a push and a pop by hand, say from the two rules of a heap why each costs O(log n), and check whether a list is a heap."
+++

**After this lesson you can** perform `heappush` and `heappop` by hand on a list, say from the two rules of a
heap why each of them costs O(log n), and check whether a given list is a heap.

## Start with a guess

The lesson "Heaps: always know the smallest" used a heap as a closed box: `heapq.heappush` puts an item in,
`heapq.heappop` hands out the smallest one, and each costs O(log n). This lesson opens the box. Before any
explanation, try the question below. A wrong guess costs nothing, and having tried first makes the explanation
stick.

::: predict
`h` is a list that `heapq` keeps as a heap. Work out on paper what the list looks like after one pop.

```python
import heapq

h = [1, 4, 2, 7, 5, 3]
heapq.heappop(h)
print(h)
```

The pop hands out the 1. The other items do not all move one place to the left. The **last** item, 3, is put
into the empty first place, and then it sinks: it swaps with 2, the smaller of the two items under it. If you
wrote `[4, 2, 7, 5, 3]`, you removed the first item as `pop(0)` does on a plain list. If you wrote
`[2, 3, 4, 5, 7]`, you sorted what was left: a heap never sorts its list.
:::

## Two rules make a heap

A reminder of the words from the lesson on trees, where the items of a tree were called nodes. The item at the
top of a tree is the **root**. The items directly under an item are its **children**, and it is their
**parent**. An item with no children is a **leaf**. The root is on level 0, its children are on level 1, their
children on level 2, and so on.

A heap is a binary tree, which means that no item has more than two children, and it obeys two rules. Every
operation on a heap has to leave both of them true.

**The shape rule: every level is full, except possibly the last one, and the last level is filled from the
left.** A tree of this shape is called **complete**. The rule buys two things. The tree can be written into a
list level by level with no empty slot anywhere, so it needs no node objects and no pointers. And the tree is
as flat as a tree of that many items can be.

**The order rule: no item is smaller than its parent.** Walk upwards from any item and the values can only fall
or stay equal. So the smallest item of all is at the root, which is index 0 of the list.

```text
            2                    index:      0  1  2  3  4  5  6
          /   \                  h       = [ 2, 5, 3, 9, 6, 8, 4 ]
        5       3                sorted  = [ 2, 3, 4, 5, 6, 8, 9 ]
       / \     / \
      9   6   8   4
```

The heap list and its sorted version agree on the first item and on little else. The order rule compares an
item with its own parent and with nothing else: the 4 at the bottom right is smaller than the 5 one level above
it, and that is allowed, because the parent of that 4 is the 3. A sorted list is always a heap, but a heap is
usually not sorted. Being only half in order is what makes a heap cheap to repair.

## Parent and children by arithmetic

To apply the order rule to a list, you must know which index is the parent of which. The list hands out its
slots level by level, two per parent, in order: slot 0 is the root, slots 1 and 2 are the children of slot 0,
slots 3 and 4 are the children of slot 1, slots 5 and 6 the children of slot 2. In general:

| | index |
|---|---|
| left child of index `i` | `2 * i + 1` |
| right child of index `i` | `2 * i + 2` |
| parent of index `i` | `(i - 1) // 2` |

`//` divides and rounds down, so both children lead back to the same parent: (5 - 1) // 2 and (6 - 1) // 2 are
both 2.

Two warnings. A child exists only if its index is inside the list: index `i` has a left child when
`2 * i + 1 < len(h)`. And the root has no parent: for index 0 the formula gives -1, which Python reads as the
last item of the list, without any error.

Step through a loop that works out, for one index after another, where its children are. The list is drawn a
second time as the tree it stands for, and `i`, `left` and `right` are marked in both drawings.

::: trace heap=h mark=h[i,left,right]
In the first three rounds, say where the left child of `i` is before the line shows you. Then watch what
happens when `left` runs past the end of the list.

```python
h = [1, 4, 2, 6, 5, 8, 3, 7]
n = len(h)
parents = 0
for i in range(n):
    left = 2 * i + 1  #? left
    right = 2 * i + 2
    if left >= n:
        break
    parents += 1
print(parents, "parents,", n - parents, "leaves")
```

`i` moved one cell per round and its children moved two. Index 3 has a left child, index 7, and no right
child, because index 8 is past the end of the list. From index 4 on there are no children at all: those items
are the leaves. In a heap of any size, half of the items (rounded up) are leaves.
:::

::: predict
`h` is a heap stored in a list. This program prints the parent of the item at index 3, and then the two
children of that item. What does it print?

```python
h = [3, 8, 5, 9, 10, 6, 7, 12, 11]
i = 3
print(h[(i - 1) // 2], h[2 * i + 1], h[2 * i + 2])
```

The parent of index 3 is index (3 - 1) // 2 = 1, which holds 8. The children are at indices 7 and 8, which
hold 12 and 11. If you answered `8 7 12`, you used the formulas for a list that starts at index 1 (children at
2i and 2i + 1). Python counts from 0, and that shifts the children by one.
:::

::: quiz
A list is read as a tree, level by level: the children of index `i` are at indices `2 * i + 1` and `2 * i + 2`.
Which of these lists is a min-heap, which means that no item is smaller than its parent?

- [ ] `[2, 3, 4, 5, 6, 7, 1]` :: Six of the seven items are in ascending order, but being nearly sorted is not the test. Find the parent of the last item, at index (6 - 1) // 2, and compare the two.
- [x] `[1, 9, 2, 10, 11, 3, 4]` :: Right. The children of 9 are 10 and 11, and the children of 2 are 3 and 4. That 3 and 4 are smaller than 9 breaks nothing, because 9 is not their parent.
- [ ] `[1, 5, 2, 6, 4, 3, 7]` :: The smallest item is in front. That is necessary, and it is not enough. Look at index 4 and at its parent, index 1.
---
One item that is smaller than its parent is enough to break a heap, wherever it is. And a list can be a heap
although it looks out of order to the eye, because most pairs of items are not parent and child.
:::

## Push: take the next free slot, then sift up

A push and a pop work in the same way. One move puts the shape right at once, and may leave the order broken
in one place. Then the order is repaired along a single path through the tree.

A push has two steps:

1. **Append.** The new item goes into the next free slot, which is the end of the list. The last level has
   grown by one item, in its left-most free place, so the shape rule holds.
2. **Sift up.** The only pair that can now break the order rule is the new item and its parent. While the item
   is smaller than its parent, swap the two. Stop when the parent is not larger than the item, or when the item
   has reached index 0.

Each swap moves the problem one level up and creates no new one: the parent that comes down was already no
larger than everything else below it, and the item that goes up is smaller still.

Push 4 onto `[2, 5, 6, 9, 7, 8]`:

| step | list | where the new item is |
|---|---|---|
| append 4 | `[2, 5, 6, 9, 7, 8, 4]` | index 6; its parent is index 2, value 6 |
| 4 < 6: swap | `[2, 5, 4, 9, 7, 8, 6]` | index 2; its parent is index 0, value 2 |
| 2 is not larger than 4: stop | `[2, 5, 4, 9, 7, 8, 6]` | index 2 |

The new item was compared with two of the six items. The 5, 9, 7 and 8 are in other branches and were never
looked at.

Now do one yourself, on a larger heap.

::: hand show=h heap=h mark=h[i]
The value 4 is being pushed onto this min-heap. It has been appended, so it sits in the last slot, index 7,
marked `i`. Sift it up: as long as the item at `i` is smaller than its parent, click the two cells that swap,
the item and its parent. The parent of index `i` is the cell at index `(i - 1) // 2`, which is the node
directly above it in the tree. You may click in the list or in the tree. Press Done when the parent is not
larger than the item, or when the item has reached index 0.

```python
h = [1, 5, 2, 7, 6, 3, 8]
h.append(4)
i = len(h) - 1
while i > 0:
    p = (i - 1) // 2
    if h[p] <= h[i]:
        break
    h[i], h[p] = h[p], h[i]  #! swap h[i], h[p]
    i = p
```

Two swaps: the 4 passed the 7 and the 5, and stopped under the 1, which is smaller. It met only the items on
its own path to the root, three out of seven. The 2, 6, 3 and 8 never moved, and nobody looked at them.
:::

## Pop: move the last item to the top, then sift down

A pop has three steps:

1. **Take the root.** `h[0]` is the smallest item, and it is the answer.
2. **Move the last item to the top.** Taking the root leaves a hole at index 0. The shape rule allows only one
   slot to disappear, the last one. So the last item is taken out of its slot and put into the hole. The shape
   is right again. The order is now usually broken at the top, because that item came from the bottom level.
3. **Sift down.** While the item is larger than its smaller child, swap it with that child. Stop when neither
   child is smaller than the item, or when it has no children.

Pop from `[2, 5, 3, 9, 6, 8, 4]`:

| step | list | where the moved item is |
|---|---|---|
| take the root, 2, and move the last item, 4, to the top | `[4, 5, 3, 9, 6, 8]` | index 0; its children are 5 and 3, the smaller is 3 |
| 4 > 3: swap | `[3, 5, 4, 9, 6, 8]` | index 2; its only child is index 5, value 8 |
| 8 is not smaller than 4: stop | `[3, 5, 4, 9, 6, 8]` | index 2 |

Step 3 says "its smaller child", and the word matters.

::: quiz
A pop on a min-heap has moved the last item, 9, to the top. The list is now `[9, 4, 6, 8, 5, 7]`, so the
children of the 9 are the 4 at index 1 and the 6 at index 2. A program swaps the 9 with the 6, the larger of
the two children, and then goes on moving the 9 further down from index 2. What is wrong with the result?

- [ ] Nothing: the 9 was larger than the 6, so the swap moved both in the right direction :: Write down the list after the swap and look at the item at index 0 and its child at index 1.
- [x] The 6 is now the parent of the 4, so the order rule is broken at the top :: Right. The repair carries on below index 2 and never returns. Swapping with the smaller child puts the smallest of the three items on top, so both pairs are in order.
- [ ] The shape rule is broken, because a level is no longer full :: A swap exchanges two values. No slot appears and none disappears, so the shape cannot change.
- [ ] Nothing that lasts: the later swaps on the way down repair it :: All the later swaps happen below index 2. Nothing visits index 0 and index 1 again.
:::

Now sift an item down yourself.

::: hand show=h heap=h mark=h[i]
A pop has taken the smallest item, 1, from this min-heap and has moved the last item, 7, into the empty root,
index 0, marked `i`. Sift it down: as long as the item at `i` is larger than the smaller of its children,
click the two cells that swap, the item and that smaller child. The children of index `i` are the cells at
indices `2 * i + 1` and `2 * i + 2`, which are the nodes directly under it in the tree. You may click in the
list or in the tree. Press Done when neither child is smaller than the item, or when it has no children.

```python
h = [1, 5, 2, 6, 8, 3, 9, 7]
top = h[0]
h[0] = h.pop()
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

Two swaps along one path: first with the 2 on the right, because 2 is the smaller child, then with the 3. In
the left half of the tree the 5 was looked at once, and the 6 and the 8 not at all. The new root is the 2, the
smallest item that was left.
:::

Python does a whole push or a whole pop in one call. Step through two of each, and predict the list after
every call. The tree is drawn next to the list, so you can do the swaps in your head on the picture.

::: trace heap=h
Before each call runs, decide what the whole list will be afterwards: where does the new item stop, and which
item sinks how far?

```python
import heapq

h = [3, 6, 4, 9, 8]
for x in [2, 7]:
    heapq.heappush(h, x)  #? h
out = []
while len(out) < 2:
    out.append(heapq.heappop(h))  #? h
print(out, h)
```

The 2 climbed to the root in two swaps. The 7 stayed in the slot where it was appended, because its parent,
the 3, is smaller. The first pop moved that 7 to the top and it sank two levels, back to the bottom. The second
pop moved it to the top again and it sank one level. After every call the tree was complete again, and the
list was never sorted.
:::

::: predict
`h` is a min-heap. Do the push and then the pop on paper, as a tree or as a list. What does this print?

```python
import heapq

h = [1, 6, 2, 9, 7, 5]
heapq.heappush(h, 4)
smallest = heapq.heappop(h)
print(smallest, h)
```

The 4 is appended at index 6. Its parent is index 2, which holds 2, so it stays where it is. The pop takes the
1 and moves the last item, that same 4, to the top. Its children are 6 and 2. It swaps with 2, the smaller one,
and stops at index 2, because its only child there is the 5. If your list starts with 6, you swapped with the
larger child. If the 4 ended in the last slot, you let it sink past the 5, which is larger than it.
:::

## Why both cost O(log n)

A push moves one item up along the path from the last slot towards the root. A pop moves one item down along
one path from the root towards a leaf. Either way there is at most one swap per level, so the cost is the
number of levels.

Each level holds twice as many items as the level above it: 1, 2, 4, 8 and so on. The shape rule does not let
a new level start before the one above is full, so the first ten levels have room for
1 + 2 + 4 + ... + 512 = 1023 items. A heap of n items therefore has about log₂ n levels. (A reminder: log₂ n is
the number of times you can halve n before you reach 1.) This is the bushiest tree from the lesson on trees,
the one whose height is about log₂ n. A tree of linked nodes can grow into one long path. A heap cannot: the
shape rule forces it to be the bushiest tree, in whatever order the items arrive.

Run this. It counts the levels by walking down the left edge of the tree, from index `i` to its left child
`2 * i + 1`, as long as that index exists. Then add `2_000_000_000` to the sizes: twice as many items make one
more level.

```python run
def levels(n):
    i = 0                    # start at the root
    count = 1
    while 2 * i + 1 < n:     # while index i has a left child
        i = 2 * i + 1        # step down to it
        count += 1
    return count

for n in (1, 7, 8, 1000, 1_000_000, 1_000_000_000):
    print(f"{n:>13,} items: {levels(n):>2} levels")
```

| operation | what it does | cost |
|---|---|---|
| read the smallest, `h[0]` | one look | O(1) |
| push | one append, then at most one swap per level | O(log n) |
| pop | one move to the top, then at most one swap per level | O(log n) |

A pop makes two comparisons per level (which child is smaller, and is that child smaller than the item) where
a push makes one. Both are O(log n) all the same. Neither needs any memory besides the list.

## Building a heap from a list: `heapify` is O(n)

You could build a heap from n items with n pushes. Each push can cost up to log₂ n swaps, so that is
O(n log n) in the worst case. `heapq.heapify(items)` rearranges the list in place in **O(n)**.

The reason, without the proof: `heapify` works from the bottom of the tree upwards and lets each item sink to
its place, and most items are near the bottom, where there is hardly anywhere to sink to. Half of the items are
leaves and do not move at all. A quarter sit one level above the leaves and can sink one level. An eighth can
sink two levels, and only the root can sink through the whole tree. Added up, that is fewer than n swaps. With
pushes it is the other way round: the many items of the bottom levels are the ones that can climb the furthest.

::: quiz
A program has a list of a million numbers and needs them arranged as a heap. Which statement about the cost is
true?

- [ ] A million pushes cost O(n) in every case, because a push is an append and an append is O(1) :: A push starts with an append, but the new item may then have to climb. How far can an item climb that arrives when the heap already holds half a million items?
- [ ] `heapq.heapify` costs O(n log n), because each of the n items may sink log₂ n levels :: Only an item at the very top has log₂ n levels below it. Count how many items sit near the bottom, and how far those can sink.
- [x] `heapq.heapify` costs O(n), because most items are near the bottom and can sink very little :: Right. Half of the items are leaves and stay where they are, a quarter can sink one level, and so on. The total stays below n swaps.
- [ ] Both ways sort the list, so both cost O(n log n) :: Neither sorts. A heap only puts each parent before its children, which is far less than a full order.
:::

::: note If you learned this with indices from 1
Many textbooks number the slots from 1, because the arithmetic looks tidier: children at 2i and 2i + 1, parent
at i // 2. Python lists start at 0, and `heapq` uses the formulas of this lesson: children at 2i + 1 and
2i + 2, parent at (i - 1) // 2. Mixing the two gives a tree in which some items have the wrong parent, and no
error message.
:::

## Your turn

::: arrange
A heap list is its tree written level by level, and each level holds twice as many items as the one above.
Build the program that prints the levels of this heap, one per line.

```python
h = [2, 5, 3, 7, 6, 8, 4, 9]
start, width = 0, 1
while start < len(h):
    print(h[start:start + width])
    start += width
    width *= 2
```
:::

::: exercise lheap01 complete
The path that a pushed item can climb. The loop is written for you. Fill in the two missing parts: when to
stop, and the step to the parent.
:::

::: exercise lheap02 write
Now check a whole list on your own. Decide first which pairs of items you have to compare, so that every
parent and child is covered.
:::

::: explain
A pop from a heap removes the item at index 0. Why does it then move the **last** item of the list into the
empty place, and not close the gap in some other way, for example by letting the smaller child of the root
move up, then the smaller child of that child, and so on?
---
The shape rule says that the tree has no gaps and that its last level is filled from the left, which is what
lets it live in a list. The only slot that can disappear without leaving a gap is the last one, so the last
item has to move, and the hole at the root is the place for it. Letting children move up one after another
would end with a hole somewhere on the bottom level, usually not in the last slot. Moving the last item keeps
the shape with one move, and one sift down along a single path repairs the order.
:::

## How to use it

You will rarely write a heap yourself, because `heapq` is there. What this lesson gives you is the reasoning
that an interviewer asks for:

- "What does a push or a pop cost, and why?" At most one swap per level, and n items fill only about log₂ n
  levels, because the tree is complete.
- "Is this list a heap?" Compare every item with its parent, at index `(i - 1) // 2`.
- "Can a heap find any item, or give me the items in order?" No. The order rule relates a parent to its
  children and to nothing else, so the only item in a known place is `h[0]` and a search is O(n). To get all
  the items in order you pop n times, which is O(n log n), the same as sorting.

For a max-heap, turn the order rule round: no item is larger than its parent. The shape, the arithmetic and
the costs stay the same.

Next, "Heap techniques: the best k, and the next of many" uses `heapq` on the two kinds of problem in which a
heap beats sorting. In the lab at the end of this module you write the push, the pop and `heapify` yourself.
