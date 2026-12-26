"""py03 · Flatten Nested Lists  (easy · 10 min)

Skills: recursion, isinstance, generators and `yield from`      Similar: LeetCode 341
Why it matters: the gentlest possible recursion exercise, and generators are how Python streams
data (file readers, data loaders, tree traversals). Interviewers like "now make it lazy".

Problem
-------
Only `list` objects are containers; everything else (int, str, tuple, dict, None, ...) is an
item and is never looked inside.

  * flatten(nested: list) -> list
      All items of an arbitrarily nested list, left to right, as one flat list. Write it
      recursively. Do not modify the input.
  * iter_flatten(nested: list) -> Iterator
      The same items, produced lazily by a generator: it must do only the work needed for the
      next item (use `yield from`).
  * flatten_depth(nested: list, depth: int) -> list
      Remove at most `depth` levels of nesting (depth >= 0). depth=0 returns a shallow copy
      (a new list with the same elements).

Examples
--------
    flatten([1, [2, [3, [4]], 5], [], "ab"])     ->  [1, 2, 3, 4, 5, 'ab']
    list(iter_flatten([[1, (2, 3)], [[[4]]]]))    ->  [1, (2, 3), 4]
    flatten_depth([1, [2, [3, [4]]]], 1)          ->  [1, 2, [3, [4]]]
    flatten_depth([1, [2, [3, [4]]]], 2)          ->  [1, 2, 3, [4]]

Constraints
-----------
Total items <= 10^5; nesting depth <= 100 (well below Python's recursion limit of ~1000).

Aim for
-------
O(total number of items and lists) time. Say what the base case and the recursive case are.
"""

from __future__ import annotations

from collections.abc import Iterator


def flatten(nested: list) -> list:
    # TODO: your code here
    raise NotImplementedError


def iter_flatten(nested: list) -> Iterator:
    # TODO: your code here
    raise NotImplementedError


def flatten_depth(nested: list, depth: int) -> list:
    # TODO: your code here
    raise NotImplementedError
