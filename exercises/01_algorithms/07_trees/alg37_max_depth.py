"""alg37 · Maximum Depth of a Binary Tree  (easy · 10 min)

Pattern: recursive DFS that returns a value                     Similar: LeetCode 104
Why it matters: the "hello world" of tree recursion. Most tree questions are this template
in disguise: handle None, solve both children, combine their answers. Writing it in two
minutes, and saying the base case out loud, buys time for the harder follow-up.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `max_depth(root: TreeNode | None) -> int`: the number of NODES on the longest
path from the root down to a leaf. An empty tree (root is None) has depth 0; a single
node has depth 1.

Examples
--------
    max_depth(from_level_list([3, 9, 20, None, None, 15, 7]))  ->  3
    max_depth(from_level_list([1, None, 2]))                   ->  2
    max_depth(from_level_list([]))                             ->  0

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500 (so recursion is fine here).

Aim for
-------
O(n) time, O(h) extra space where h is the height. State the base case first.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass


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


def max_depth(root: TreeNode | None) -> int:
    # TODO: your code here
    raise NotImplementedError
