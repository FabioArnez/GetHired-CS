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

# >>> HIDE
HINTS = [
    "What is the depth of an empty tree? If you already knew the depths of the two subtrees, "
    "what would the depth of the whole tree be?",
    "depth(None) = 0 and depth(node) = 1 + max(depth(node.left), depth(node.right)).",
    "Without recursion: BFS with a {{deque :: queue :: VecDeque}}, one loop iteration per level, and "
    "count the levels.",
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


def max_depth(root: TreeNode | None) -> int:
    # >>> SOLUTION
    if root is None:  # base case: an empty subtree contributes no nodes
        return 0
    # Solve both children (trust the recursion), then combine: this node + the deeper side.
    return 1 + max(max_depth(root.left), max_depth(root.right))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (every node is visited once), O(h) space for the call stack:
#   O(log n) for a balanced tree, O(n) for a tree shaped like a linked list.
#
# Pitfalls:
#   * Depth here counts NODES (LeetCode convention). "Height" is often counted in EDGES (a leaf
#     has height 0). Ask which one the interviewer means: the answers differ by 1.
#   * Python's recursion limit is about 1000 frames. For a degenerate tree deeper than that, say
#     so and switch to the iterative version (sys.setrecursionlimit is worth mentioning, not
#     relying on: a very deep C stack can still crash the interpreter).
#
# Iterative version (BFS, count the levels):
#     if root is None:
#         return 0
#     depth, queue = 0, deque([root])
#     while queue:
#         depth += 1
#         for _ in range(len(queue)):          # exactly the nodes of the current level
#             node = queue.popleft()
#             if node.left: queue.append(node.left)
#             if node.right: queue.append(node.right)
#     return depth
#
# Follow-ups interviewers like:
#   * Minimum depth (LeetCode 111)? Careful: a node with ONE child is not a leaf, so
#     1 + min(depth(l), depth(r)) is wrong there (it returns 1 via the missing child).
#     BFS that stops at the first leaf is the cleanest answer.
#   * Is the tree height-balanced (LeetCode 110)? Same post-order recursion; return -1 as a
#     "not balanced" sentinel so the whole check stays O(n) instead of O(n log n) or O(n^2).
#   * N-ary tree? 1 + max over the children, with max(..., default=0).
# Related: alg39 (this recursion plus a running best), alg40 (BFS by level).
# <<< HIDE
