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

# >>> HIDE
HINTS = [
    "Step 1: which index has no parent? The climb must stop there, before the parent formula is used on it.",
    "Step 2: the parent of index i is at `(i - 1) // 2`. Check it on the picture: both children of index 2, "
    "the indices 5 and 6, give (5 - 1) // 2 == 2 and (6 - 1) // 2 == 2.",
    "Step 1 is `if i == 0: break`. Step 2 is `i = (i - 1) // 2`.",
]
# <<< HIDE


def path_to_root(h: list[int], i: int) -> list[int]:
    path: list[int] = []
    while True:
        path.append(h[i])  # note the value at index i
        # 1. Stop climbing when index i is the root.
        # >>> SOLUTION
        if i == 0:
            break
        # <<< SOLUTION
        # 2. Move i to the index of its parent.
        # >>> SOLUTION
        i = (i - 1) // 2
        # <<< SOLUTION
    return path


# >>> HIDE
# Notes
# -----
# Complexity: every step moves i one level up, and a heap of n items has about log2(n) levels: O(log n) time.
#   For a million items the path has at most 20 values.
# Why step 1 matters in Python: for the root the formula gives (0 - 1) // 2 == -1, and `h[-1]` is not an error.
#   It is the LAST item of the list. Without the stop, the loop would read the last item and then stay at
#   index -1 for ever, because (-1 - 1) // 2 is -1 again.
# What the path tells you: in a heap every value on it is less than or equal to the one before, because each
#   is the parent of the one before. So the path read upwards never rises, although the list as a whole is
#   not sorted.
# This path is the whole world of a push: the new item starts in the last slot and is compared with these
#   values only, one after the other. That is why a push costs O(log n).
# The twist compared with the lesson: the lesson computed one parent at a time. Here the formula runs in a loop,
#   and the loop needs a stop that the formula does not give you.
# <<< HIDE
