"""alg40 · Level-Order Traversal  (medium · 20 min)

Pattern: BFS by level with a deque                              Similar: LeetCode 102
Why it matters: "BFS, one level at a time" is the template behind right-side views,
zig-zag orders, shortest paths in unweighted graphs and multi-source flood fills. The
one idea to own is `for _ in range(len(queue))`: it processes exactly one level.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `level_order(root: TreeNode | None) -> list[list[int]]`: the node values grouped
by depth, top level first, each level listed from left to right. An empty tree gives [].

Examples
--------
    level_order(from_level_list([3, 9, 20, None, None, 15, 7]))  ->  [[3], [9, 20], [15, 7]]
    level_order(from_level_list([1, 2, None, 3]))                ->  [[1], [2], [3]]
    level_order(from_level_list([]))                             ->  []

Constraints
-----------
0 <= number of nodes <= 10^4.

Aim for
-------
O(n) time, O(w) extra space where w is the widest level. {{Use collections.deque:
list.pop(0) is O(n) per call. :: Use a `queue`: erasing
the first element of a vector is O(n) per call. :: Use a `VecDeque`:
`Vec::remove(0)` is O(n) per call.}}
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "A queue visits nodes in exactly the order you want. The difficulty is knowing where one "
    "level ends and the next begins.",
    "At the start of each round, the queue holds exactly one full level. Read len(queue) BEFORE "
    "popping: that many nodes belong to this level.",
    "while queue: level = []; for _ in range(len(queue)): pop a node, append its value to level, "
    "push its non-None children; then append level to the result.",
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


def level_order(root: TreeNode | None) -> list[list[int]]:
    # >>> SOLUTION
    if root is None:
        return []
    levels: list[list[int]] = []
    queue = deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):  # len() is read once: exactly the nodes of this level
            node = queue.popleft()
            level.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        levels.append(level)
    return levels
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time; the queue holds at most two adjacent levels, so O(w) space
#   (up to n/2 for the last level of a complete tree).
#
# Pitfalls:
#   * list.pop(0) shifts the whole list: O(n) per pop, O(n^2) overall. Use deque.popleft().
#   * `for _ in range(len(queue))` evaluates len once, before the loop: children appended
#     during the loop are NOT processed in this round. That is exactly what we want.
#   * Pushing None children and filtering later works but doubles the queue; check first.
#
# DFS alternative (also O(n), and handy when you need the depth anyway):
#     def dfs(node, depth):
#         if node is None: return
#         if depth == len(levels): levels.append([])
#         levels[depth].append(node.val)
#         dfs(node.left, depth + 1); dfs(node.right, depth + 1)
#   Left before right keeps each level in left-to-right order.
#
# Follow-ups interviewers like:
#   * Zig-zag order (LeetCode 103)? Same BFS; reverse every other level (or appendleft into a
#     deque for odd levels).
#   * Bottom-up order (LeetCode 107)? Reverse the result at the end.
#   * Average / max of each level (LeetCode 637 / 515)? Reduce `level` instead of storing it.
#   * Connect each node to its right neighbour (LeetCode 116)? Same loop; link consecutive pops.
# Related: alg41 (last element of each level), alg37 (count the levels), alg57 (multi-source
# BFS by level on a grid).
# <<< HIDE
