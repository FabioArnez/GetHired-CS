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

# >>> HIDE
HINTS = [
    "Loop over the items: if isinstance(item, list) recurse into it, otherwise it is an item.",
    "flatten: pass one output list down the recursion (a nested helper that appends) instead of "
    "building and concatenating many small lists.",
    "iter_flatten: `yield item` for items, `yield from iter_flatten(item)` for sub-lists. "
    "flatten_depth: recurse with depth - 1 and stop flattening when depth reaches 0.",
]
# <<< HIDE


def flatten(nested: list) -> list:
    # >>> SOLUTION
    out: list = []

    def walk(xs: list) -> None:
        for item in xs:
            if isinstance(item, list):
                walk(item)  # recursive case: a sub-list
            else:
                out.append(item)  # base case: an item

    walk(nested)
    return out
    # <<< SOLUTION


def iter_flatten(nested: list) -> Iterator:
    # >>> SOLUTION
    for item in nested:
        if isinstance(item, list):
            yield from iter_flatten(item)  # delegate to the sub-generator
        else:
            yield item
    # <<< SOLUTION


def flatten_depth(nested: list, depth: int) -> list:
    # >>> SOLUTION
    if depth == 0:
        return list(nested)  # shallow copy: new outer list, same elements
    out: list = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten_depth(item, depth - 1))
        else:
            out.append(item)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(N + L) time for N items and L lists; recursion depth = nesting depth.
# Pitfalls:
#   * `out.extend(flatten(item))` at every level copies each item once per level above it:
#     O(N * depth) on deep inputs. Passing one accumulator (as above) is O(N).
#   * Checking for "iterable" instead of `list` recurses into strings forever: "a" is an
#     iterable whose only element is "a". Decide explicitly what counts as a container.
#   * Deep nesting (> ~1000 levels) raises RecursionError. Iterative fix with an explicit
#     stack of iterators:
#         stack, out = [iter(nested)], []
#         while stack:
#             for item in stack[-1]:
#                 if isinstance(item, list):
#                     stack.append(iter(item)); break
#                 out.append(item)
#             else:
#                 stack.pop()
# Generators: calling a generator function runs NO code; the body runs on each next().
#   So errors inside it (e.g. a validation) surface only at the first next() (see py09).
#   A generator can be consumed once; list(g) twice gives [] the second time.
# `yield from g` forwards every value of g (and send/throw/return values), replacing
#   `for x in g: yield x`.
# Follow-ups: flatten a dict of dicts into "a.b.c" keys (same recursion, carry the path);
#   the LeetCode 341 iterator class (next/hasNext) is iter_flatten plus one item of lookahead.
# Related: py09 (generators), alg tree traversals (recursion vs explicit stack).
# <<< HIDE
