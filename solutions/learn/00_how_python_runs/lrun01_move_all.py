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

# >>> HIDE
HINTS = [
    "Inside the function, `src` and `dst` are second names for the caller's two lists. A change made to those "
    "objects through these names is a change the caller sees.",
    "Step 2 is one call of a list method on `dst`: the one that adds `x` at the end.",
    "Step 3: `src = []` has a bare name on the left of `=`, so it would only move the function's own name. "
    "Use a list method that changes the object instead.",
    "`dst.append(x)` inside the loop, and `src.clear()` after it.",
]
# <<< HIDE


def move_all(src: list[int], dst: list[int]) -> None:
    for x in src:  # 1. read through the parameter: `src` is one more name for the caller's list
        # 2. change an object: put x at the end of the list that the caller knows as `dst`.
        # >>> SOLUTION
        dst.append(x)
        # <<< SOLUTION
    # 3. change an object: empty the caller's `src` list. It must stay the same object, with no items left.
    # >>> SOLUTION
    src.clear()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Both missing lines change an object, and neither moves a name. That is the whole exercise.
# `src = []` in step 3 would move the function's own name to a new empty list. The caller's list would keep all
#   its items. The mistake is easy to miss, because `print(src)` inside the function shows `[]`.
# Other correct spellings of step 3: `del src[:]` and `src[:] = []`. Both reach into the object.
# `dst += [x]` also works in step 2: for a list, `+=` changes the object in place. `dst = dst + [x]` does not:
#   it builds a new list and moves the function's own name, so the caller sees nothing. The next lesson
#   ("Change it, or make a new one?") is about exactly this difference.
# What if the caller passes the same list twice, `move_all(a, a)`? Then `src` and `dst` are two names for one
#   object. The loop appends to the list it is walking, so it never reaches the end. The problem statement rules
#   this out; a careful version starts with `if src is dst: return`.
# Cost: one step per item of `src`, and no extra memory.
# <<< HIDE
