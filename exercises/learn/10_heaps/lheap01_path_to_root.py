"""lheap01 · The Path to the Root  (easy · 6 min)

Lesson: Inside a heap: a tree kept in a list (learn/10_heaps)
Kind: complete the missing lines. The loop is given.

Problem
-------
`h` is a heap stored in a list, so the children of index `i` are at `2 * i + 1` and `2 * i + 2`. Return the
values on the path from index `i` up to the root: first `h[i]`, then the value of its parent, then the value of
the parent's parent, and so on. The last value is always `h[0]`.

These are the only items that a value pushed into slot `i` can ever be compared with.

Examples
--------
    path_to_root([2, 5, 3, 9, 6, 8, 4], 4)   ->  [6, 5, 2]
    path_to_root([2, 5, 3, 9, 6, 8, 4], 6)   ->  [4, 3, 2]
    path_to_root([2, 5, 3, 9, 6, 8, 4], 1)   ->  [5, 2]
    path_to_root([2, 5, 3, 9, 6, 8, 4], 0)   ->  [2]        (the root is the whole path)

Constraints
-----------
1 <= len(h) and 0 <= i < len(h). The function only reads `h`.

Aim for
-------
O(log n) time: one step per level of the tree, never a scan of the list.
"""

from __future__ import annotations


def path_to_root(h: list[int], i: int) -> list[int]:
    path: list[int] = []
    while True:
        path.append(h[i])  # note the value at index i
        # 1. Stop climbing when index i is the root.
        # TODO: your code here
        raise NotImplementedError
        # 2. Move i to the index of its parent.
        # TODO: your code here
        raise NotImplementedError
    return path
