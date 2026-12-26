"""alg39 · Diameter of a Binary Tree  (easy · 20 min)

Pattern: post-order DFS returning a height + a running best      Similar: LeetCode 543
Why it matters: the key tree-recursion trick. The recursive function RETURNS one thing
(the height, needed by the parent) while it UPDATES another (the best answer, which may
bend through any node). The same split appears in max path sum, longest univalue path
and many tree DP questions.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `diameter(root: TreeNode | None) -> int`: the number of EDGES on the longest
path between any two nodes of the tree. The path follows parent-child links, may go up
and then down, and does not have to pass through the root. An empty tree and a single
node both have diameter 0.

Examples
--------
    diameter(from_level_list([1, 2, 3, 4, 5]))  ->  3      # 4 - 2 - 1 - 3 (or 5 - 2 - 1 - 3)
    diameter(from_level_list([1, 2]))           ->  1
    diameter(from_level_list([]))               ->  0

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500.

Aim for
-------
O(n) time: one post-order pass. Computing a height from scratch at every node is O(n^2)
on a chain; avoid it.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Any path has a single highest node where it 'bends'. If the path bends at node v, how long "
    "can it be, in terms of the subtrees of v?",
    "Through v: height(v.left) + height(v.right) edges, where height counts nodes on the longest "
    "downward path (height(None) = 0). The answer is the max of this over all v.",
    "Write one recursive height(node) that also updates an outer `best` {{variable (nonlocal) :: "
    "variable (captured by reference: [&]) :: value (passed along as &mut i32)}} with left + right "
    "before returning 1 + max(left, right).",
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


def diameter(root: TreeNode | None) -> int:
    # >>> SOLUTION
    best = 0  # longest path seen so far, in edges

    def height(node: TreeNode | None) -> int:
        """Nodes on the longest downward path starting at `node` (0 for an empty subtree)."""
        nonlocal best
        if node is None:
            return 0
        left, right = height(node.left), height(node.right)
        # The longest path that bends at `node` uses `left` edges into the left subtree and
        # `right` edges into the right one (a subtree of height h is h edges away).
        best = max(best, left + right)
        return 1 + max(left, right)  # what the PARENT needs: only one arm can continue upwards

    height(root)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (each node's height is computed exactly once), O(h) stack.
#
# Pitfalls:
#   * Returning height(root.left) + height(root.right) only: the longest path need not go
#     through the root (e.g. a root with one huge bushy left subtree and nothing on the right).
#   * Calling a separate height() at every node: correct but O(n^2) on a chain.
#   * Nodes vs edges: here height counts nodes, so left + right is already in edges. If you
#     define height in edges (leaf = 0, None = -1), the bend is left + right + 2. Pick one
#     convention and say it out loud.
#   * `best` must be nonlocal (or a one-element list / an attribute); assigning to it inside
#     the nested function without `nonlocal` raises UnboundLocalError.
#
# Follow-ups interviewers like:
#   * Binary Tree Maximum Path Sum (LeetCode 124): same shape. Return the best downward sum
#     node.val + max(0, left, right); update best with node.val + max(0, left) + max(0, right).
#     The max(0, .) drops a negative arm.
#   * Diameter of a general tree / graph that is a tree: keep the two largest child heights;
#     or BFS from any node to the farthest node u, then BFS from u: the farthest distance is
#     the diameter (the "double BFS" trick).
#   * Longest univalue path (LeetCode 687): an arm only extends if the child has the same value.
# Related: alg37 (the height recursion), alg43 (another "return one thing, decide at the
# bend" recursion).
# <<< HIDE
