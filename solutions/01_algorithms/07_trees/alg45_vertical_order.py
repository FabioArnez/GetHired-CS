"""alg45 · Vertical Order Traversal  (medium · 30 min)

Pattern: traversal with coordinates, then sort by a key tuple   Similar: LeetCode 987 (and 314)
Why it matters: tests whether you pin down an ordering precisely before coding, and
whether you reach for "collect (key, value) pairs, sort once" instead of juggling several
nested structures. Tuple sort keys are the Python idiom for multi-level tie-breaking.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Give every node a (row, column) position: the root is at (0, 0); the left child of a node
at (r, c) is at (r + 1, c - 1) and its right child at (r + 1, c + 1).

Implement `vertical_order(root: TreeNode | None) -> list[list[int]]`: one list per column,
from the left-most column to the right-most. Inside a column, order the values
  1. by row, top to bottom, then
  2. for nodes sharing the same row AND column, by value, smallest first.
An empty tree gives [].

Examples
--------
    vertical_order(from_level_list([3, 9, 20, None, None, 15, 7]))  ->  [[9], [3, 15], [20], [7]]
    vertical_order(from_level_list([1, 2, 3, 4, 5, 6, 7]))          ->  [[4], [2], [1, 5, 6], [3], [7]]
    vertical_order(from_level_list([1, 2, 3, 4, 6, 5, 7]))          ->  [[4], [2], [1, 5, 6], [3], [7]]

In the last two examples, 5 and 6 share position (2, 0), so they are sorted by value.

Constraints
-----------
0 <= number of nodes <= 10^4; values may repeat.

Aim for
-------
O(n log n) time (one sort), O(n) extra space.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Walk the tree (any traversal) and record, for every node, its column, its row and its value.",
    "The required order is exactly lexicographic order on the tuple (column, row, value): sort "
    "the recorded triples once.",
    "After sorting, scan the triples and start a new output list whenever the column changes.",
]
# <<< HIDE


# ----------------------------------------------------------------------------- given (do not edit)


@dataclass(eq=False)  # eq=False: nodes compare and hash by identity, like LeetCode's TreeNode
class TreeNode:
    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None


def from_level_list(values: list[int | None]) -> TreeNode | None:
    """Build a tree from a LeetCode-style level-order list, None marking a missing child.

    [1, 2, 3, None, 4] is 1 with children 2 and 3, and 4 as the right child of 2.
    """
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def to_level_list(root: TreeNode | None) -> list[int | None]:
    """Inverse of from_level_list: level-order values, None for missing children, trailing Nones trimmed."""
    out: list[int | None] = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


# ----------------------------------------------------------------------------- your code


def vertical_order(root: TreeNode | None) -> list[list[int]]:
    # >>> SOLUTION
    triples: list[tuple[int, int, int]] = []  # (column, row, value): the sort key IS the spec
    stack = [(root, 0, 0)] if root is not None else []  # (node, row, column); order does not matter
    while stack:
        node, row, col = stack.pop()
        triples.append((col, row, node.val))
        if node.left is not None:
            stack.append((node.left, row + 1, col - 1))
        if node.right is not None:
            stack.append((node.right, row + 1, col + 1))

    triples.sort()  # column, then row, then value: all three rules in one sort
    columns: list[list[int]] = []
    prev_col = None
    for col, _, val in triples:
        if col != prev_col:  # columns are contiguous integers, but checking change is simpler
            columns.append([])
            prev_col = col
        columns[-1].append(val)
    return columns
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) traversal + O(n log n) sort; O(n) space.
#
# Pitfalls:
#   * Using DFS order inside a column: a deep node of the left subtree is visited before a
#     shallow node of the right subtree that shares its column. The row must be part of the key.
#   * Using BFS order for ties (LeetCode 314's rule: left-to-right as encountered) when the spec
#     says "by value" (LeetCode 987). In [1, 2, 3, 4, 6, 5, 7], BFS gives 6 before 5. Read the
#     tie-break rule twice; ask if it is not stated.
#   * dict keyed by column + sorted(dict) at the end also works; so does tracking min/max column
#     and indexing a list with col - min_col (O(n) buckets, then sort within buckets).
#
# Faster variant: bucket by column (the range of columns is at most n wide), then sort each
# bucket by (row, value). Same worst case, but the sorts are smaller.
#
# Follow-ups interviewers like:
#   * Top view / bottom view of a tree? Per column keep only the smallest / largest row
#     (BFS gives the first / last node per column for free).
#   * "Vertical sum"? Accumulate per column instead of listing values.
#   * Why tuples? Python compares tuples element by element, so sorting (col, row, val) encodes
#     "by column, then row, then value" with no custom comparator.
# Related: alg40 (grouping by row), alg41 (one node per row).
# <<< HIDE
