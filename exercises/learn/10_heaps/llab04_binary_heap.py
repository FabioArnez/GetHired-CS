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


class MinHeap:
    def __init__(self, values: list[Any] | None = None) -> None:
        self.items: list[Any] = []  # the tree, level by level: the children of items[i] are items[2i+1], items[2i+2]
        if values is not None:
            self.items = list(values)  # a copy: the caller's list is left alone
            self.heapify()  # step 3

    # --- step 1
    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def peek(self) -> Any:
        # TODO: your code here
        raise NotImplementedError

    def push(self, x: Any) -> None:
        # TODO: your code here
        raise NotImplementedError

    def _sift_up(self, i: int) -> None:
        """The item at index i may be smaller than its parent: move it up until it is not."""
        # TODO: your code here
        raise NotImplementedError

    # --- step 2
    def pop(self) -> Any:
        # TODO: your code here
        raise NotImplementedError

    def _sift_down(self, i: int) -> None:
        """The item at index i may be larger than a child: move it down until it is not."""
        # TODO: your code here
        raise NotImplementedError

    # --- step 3
    def heapify(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 4
    def replace(self, x: Any) -> Any:
        # TODO: your code here
        raise NotImplementedError
