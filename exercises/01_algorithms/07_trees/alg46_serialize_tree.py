"""alg46 · Serialise and Deserialise a Binary Tree  (hard · 35 min)

Pattern: pre-order DFS with null markers + a token iterator      Similar: LeetCode 297
Why it matters: a design question in miniature. You choose a format, argue why it is
unambiguous, and write both directions so they agree. The same thinking applies to
checkpoint formats, wire protocols and caching model outputs.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement two functions:
  * `serialize(root: TreeNode | None) -> str` encodes a tree (possibly empty) as a string;
  * `deserialize(data: str) -> TreeNode | None` rebuilds a tree with the same shape and values.

Any format is allowed; the tests only check the round trip:
to_level_list(deserialize(serialize(root))) == to_level_list(root).
Rules:
  * Values are arbitrary ints (negative, multi-digit) and may repeat.
  * The string must carry all the information: no globals, caches or class attributes that
    remember trees between calls.
  * Do not call from_level_list / to_level_list inside your functions (they already solve
    half the problem; the tests forbid it). Design your own format.

Examples
--------
    s = serialize(from_level_list([1, 2, 3, None, None, 4, 5]))    # e.g. "1,2,#,#,3,4,#,#,5,#,#"
    to_level_list(deserialize(s))  ->  [1, 2, 3, None, None, 4, 5]
    deserialize(serialize(None))   ->  None

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500.

Aim for
-------
O(n) time and space for both directions. Build the string with "".join / ",".join, not
repeated += in a loop.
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


def serialize(root: TreeNode | None) -> str:
    # TODO: your code here
    raise NotImplementedError


def deserialize(data: str) -> TreeNode | None:
    # TODO: your code here
    raise NotImplementedError
