"""lrun01 · Move Everything to Another List  (easy · 8 min)

Lesson: Names are labels, not boxes (learn/00_how_python_runs)
Kind: complete the missing lines. The loop is given.

Problem
-------
`src` and `dst` are two different list objects that belong to the caller. Move every item of `src` to the end
of `dst`, keeping the order. When the function ends:

  * the caller's `dst` list holds its old items, followed by the items that were in `src`;
  * the caller's `src` list is empty.

The function returns nothing. The caller goes on using its own two lists, so both must be changed as objects:
a new list made inside the function is of no use to the caller.

Examples
--------
    src = [1, 2]
    dst = [9]
    move_all(src, dst)
    dst   ->  [9, 1, 2]
    src   ->  []

    src = []
    dst = [5]
    move_all(src, dst)
    dst   ->  [5]
    src   ->  []

Aim for
-------
One pass over `src`. No new list is needed anywhere.
"""

from __future__ import annotations


def move_all(src: list[int], dst: list[int]) -> None:
    for x in src:  # 1. read through the parameter: `src` is one more name for the caller's list
        # 2. change an object: put x at the end of the list that the caller knows as `dst`.
        # TODO: your code here
        raise NotImplementedError
    # 3. change an object: empty the caller's `src` list. It must stay the same object, with no items left.
    # TODO: your code here
    raise NotImplementedError
