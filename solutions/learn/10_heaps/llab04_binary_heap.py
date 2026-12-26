"""llab04 · Build a Binary Heap  (medium · 40 min)

Lesson: Lab: build a binary heap (learn/10_heaps)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `MinHeap`: a collection that always knows its smallest item. It is a binary tree kept in a plain
Python list, `self.items`:

  * shape: the list has no gaps; the children of `items[i]` are `items[2 * i + 1]` and `items[2 * i + 2]`, and
    the parent of `items[i]` is `items[(i - 1) // 2]`;
  * order: no item is smaller than its parent, so `items[0]` is the smallest.

Every method must leave both rules true. The tests read `self.items` after each call and check them, so keep
that name and store nothing else in the list.

On `self.items` you may use indexing, `len`, `append(x)` and `pop()` (both at the END of the list, where they
are O(1)), and nothing else. No `heapq`, no `sort`, `sorted` or `min`, no `insert` and no `pop(0)`.

`__init__` is given. The two helpers `_sift_up(i)` and `_sift_down(i)` are for your own use: every method but
`peek` needs one of them. The tests never call the helpers directly.

Interface. n is the number of items; a comparison is one `<` between two items.

    MinHeap()            an empty heap
    MinHeap(values)      a heap of the items of the list `values` (the list is copied,           O(n)
                         then `heapify` runs)
    len(h)               the number of items                                                     O(1)
    h.peek()             the smallest item, which stays in the heap                              O(1), no comparison
    h.push(x)            add x: put it at the end of the list and sift it up; returns None       O(log n)
    h.pop()              remove and return the smallest item: the last item of the list          O(log n)
                         takes its place at the top and is sifted down
    h.heapify()          rearrange `self.items`, whatever order it is in, into a heap:           O(n)
                         sift down every item that has a child, from the last such item back
                         to index 0. Not n pushes: those cost O(n log n). Returns None.
    h.replace(x)         remove and return the smallest item and add x, in one move: x is        O(log n)
                         written at the top and sifted down. The smallest item is returned
                         even when x is smaller than it.

`peek`, `pop` and `replace` raise `IndexError` on an empty heap.

Items can be anything that `<` can compare: numbers, strings, or tuples such as `(priority, name)`. Equal items
are allowed; which of two equal items comes out first is up to you.

Examples
--------
    h = MinHeap()
    h.push(5); h.push(3); h.push(8); h.push(1)
    h.items            ->  [1, 3, 8, 5]
    h.peek()           ->  1
    h.pop()            ->  1
    h.items            ->  [3, 5, 8]
    h.replace(9)       ->  3
    h.items            ->  [5, 9, 8]
    h.replace(2)       ->  5        (2 is smaller than 5, and 5 is still what comes out)
    h.peek()           ->  2

    MinHeap([9, 4, 7, 1, 2, 6, 3]).items   ->  [1, 2, 3, 4, 9, 6, 7]

Aim for
-------
The costs in the interface: one path up or down the tree for `push`, `pop` and `replace`, and a `heapify` that
makes fewer than n swaps in all.
"""

from __future__ import annotations

from typing import Any

STEPS = [
    "`__len__`, `peek` and `push`: a new item goes to the end of the list and sifts up",
    "`pop`: the last item takes the place of the top and sifts down (`IndexError` when empty)",
    "`heapify`: any list becomes a heap in O(n), by sifting down from the last parent back to the root",
    "`replace`: the top goes out and a new item goes in, with a single sift down",
]

# >>> HIDE
# gym: property MinHeap.items
HINTS = [
    "Step 1, `_sift_up(i)`: while `i > 0`, compute `parent = (i - 1) // 2`. If `items[i] < items[parent]`, swap "
    "the two and go on from `parent`; otherwise stop. `push(x)` is `self.items.append(x)` and then "
    "`self._sift_up(len(self.items) - 1)`.",
    "Step 2, `pop`: remember `items[0]`, take the last item off with `self.items.pop()`, and if the list is not "
    "empty now, write that item at index 0 and sift it down. `_sift_down(i)`: the left child is at `2 * i + 1`; "
    "if that index is beyond the list, stop. If there is a right child and it is smaller than the left one, use "
    "the right one. If the child is smaller than `items[i]`, swap and go on from the child; otherwise stop.",
    "Step 3: items without a child need nothing, because each is a heap of one item already. The last item that "
    "has a child sits at index `len(self.items) // 2 - 1`. Call `_sift_down(i)` for that index, then for every "
    "index before it, down to 0: `for i in range(len(self.items) // 2 - 1, -1, -1)`.",
    "Step 4: `replace(x)` is `pop` without the shuffle at the end of the list: remember `items[0]`, write x at "
    "index 0, sift down from 0, return what you remembered. Do not compare x with the old top first: the old "
    "top goes out whatever x is.",
]
# <<< HIDE


class MinHeap:
    def __init__(self, values: list[Any] | None = None) -> None:
        self.items: list[Any] = []  # the tree, level by level: the children of items[i] are items[2i+1], items[2i+2]
        if values is not None:
            self.items = list(values)  # a copy: the caller's list is left alone
            self.heapify()  # step 3

    # --- step 1
    def __len__(self) -> int:
        # >>> SOLUTION
        return len(self.items)
        # <<< SOLUTION

    def peek(self) -> Any:
        # >>> SOLUTION
        if not self.items:
            raise IndexError("peek at an empty heap")
        return self.items[0]
        # <<< SOLUTION

    def push(self, x: Any) -> None:
        # >>> SOLUTION
        self.items.append(x)  # the only place that keeps the shape rule: the next free position
        self._sift_up(len(self.items) - 1)
        # <<< SOLUTION

    def _sift_up(self, i: int) -> None:
        """The item at index i may be smaller than its parent: move it up until it is not."""
        # >>> SOLUTION
        items = self.items
        while i > 0:
            parent = (i - 1) // 2
            if not items[i] < items[parent]:
                break
            items[i], items[parent] = items[parent], items[i]
            i = parent
        # <<< SOLUTION

    # --- step 2
    def pop(self) -> Any:
        # >>> SOLUTION
        if not self.items:
            raise IndexError("pop from an empty heap")
        top = self.items[0]
        last = self.items.pop()  # the last position is the only one that can go without leaving a gap
        if self.items:
            self.items[0] = last
            self._sift_down(0)
        return top
        # <<< SOLUTION

    def _sift_down(self, i: int) -> None:
        """The item at index i may be larger than a child: move it down until it is not."""
        # >>> SOLUTION
        items = self.items
        n = len(items)
        while True:
            child = 2 * i + 1
            if child >= n:  # no children: a leaf
                break
            if child + 1 < n and items[child + 1] < items[child]:
                child += 1  # the smaller child, so that what moves up is no larger than its new sibling
            if not items[child] < items[i]:
                break
            items[i], items[child] = items[child], items[i]
            i = child
        # <<< SOLUTION

    # --- step 3
    def heapify(self) -> None:
        # >>> SOLUTION
        for i in range(len(self.items) // 2 - 1, -1, -1):  # from the last item that has a child, back to the root
            self._sift_down(i)
        # <<< SOLUTION

    # --- step 4
    def replace(self, x: Any) -> Any:
        # >>> SOLUTION
        if not self.items:
            raise IndexError("replace on an empty heap")
        top = self.items[0]
        self.items[0] = x  # the shape does not change, so only the order needs repair: one sift down
        self._sift_down(0)
        return top
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Costs: `peek` and `len` O(1). `push`, `pop` and `replace` follow one path between the root and a leaf, and a
#   tree of n items has about log2(n) levels: O(log n). `heapify` is O(n). Memory: the list and nothing else.
# Why `heapify` is O(n): half of the items are leaves and are not touched. A quarter can fall one level, an
#   eighth two levels, and so on: n/4 * 1 + n/8 * 2 + n/16 * 3 + ... is less than n. Pushing the items one by one
#   puts the long paths where the many items are (at the bottom, climbing up), which is O(n log n) when the
#   input arrives in descending order.
# Why the last item goes to the top in `pop`: removing the root leaves a hole at the top, and the only position
#   that can disappear without breaking the shape rule is the last one. Moving the last item into the hole
#   keeps the shape; the order rule is then repaired along one path.
# Why the SMALLER child in `_sift_down`: the child that moves up becomes the parent of the other child.
# Common bugs: forgetting that the right child may not exist (`child + 1 < n`); `pop` on a heap of one item
#   (after `items.pop()` the list is empty and there is no index 0 to write to); starting `heapify` at index 0
#   and going forwards (an item sifted down early can land above a subtree that is not a heap yet).
# What Python's own heapq does differently:
#   - It is a set of functions on a plain list (`heappush(heap, x)`), not a class: there is no object that owns
#     the list.
#   - `heappop` does not compare the moved item on its way down. It lets the smaller child rise all the way to
#     a leaf and then sifts the moved item up from there. The moved item came from the bottom and mostly belongs
#     near the bottom, so this saves comparisons.
#   - `heapq.heapreplace(heap, x)` is this lab's `replace`. `heapq.heappushpop(heap, x)` is the other order (push
#     first, then pop), so it hands x straight back when x is not larger than the top.
#   - `heapq.heapify` is the same bottom-up loop.
# Follow-up questions: "a max-heap?" (turn the comparisons round, or store negated keys). "Change the priority
#   of an item that is in the heap?" (you would need to know its index: keep a dict from item to index and
#   update it in every swap, or push a new entry and skip stale ones when they come out). "Is a sorted list a
#   heap?" (yes; most heaps are not sorted lists).
# <<< HIDE
