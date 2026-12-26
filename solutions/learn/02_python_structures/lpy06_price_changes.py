"""lpy06 · What Changed Between Two Price Lists?  (easy · 15 min)

Lesson: Dicts and sets: finding without searching (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
A price list is a list of tuples `(name, price)`. A name appears at most once in a price list, and the entries
are in no particular order. You are given yesterday's list `old` and today's list `new`.

Return a tuple of three lists of names, `(added, removed, changed)`:

  * added:    the names that are in `new` but not in `old`
  * removed:  the names that are in `old` but not in `new`
  * changed:  the names that are in both, with a different price

Each of the three lists must be sorted alphabetically (the order `sorted` gives).

Examples
--------
    old = [("tea", 3), ("milk", 2), ("jam", 5)]
    new = [("jam", 6), ("tea", 3), ("rice", 4)]
    price_changes(old, new)                    ->  (["rice"], ["milk"], ["jam"])

    price_changes([], [("a", 1)])              ->  (["a"], [], [])
    price_changes([("a", 1)], [("a", 1)])      ->  ([], [], [])
    price_changes([("b", 1), ("a", 1)], [])    ->  ([], ["a", "b"], [])

Constraints
-----------
0 <= len(old), len(new) <= 10^5. Names are strings, prices are whole numbers.

Aim for
-------
O(n + m) time on average to find the three groups, plus the sorting of the answers. Searching one list for
every name of the other list would be O(n * m).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "You will ask many times 'is this name in the other list?' and 'what was its price there?'. A list can "
    "only answer by searching. Which structure answers both in one step?",
    "`dict(old)` turns the list of (name, price) tuples into a dict from name to price, in O(n). Do the same "
    "for `new`.",
    "The names of a dict form a set: `set(before)`. Added is `set(after) - set(before)`, removed is the "
    "difference the other way round, and `set(before) & set(after)` holds the names that are in both.",
    "For the names in both, compare `before[name] != after[name]`. A set has no order, so pass each group "
    "through `sorted(...)` before you return the three lists.",
]
# <<< HIDE


def price_changes(
    old: list[tuple[str, int]], new: list[tuple[str, int]]
) -> tuple[list[str], list[str], list[str]]:
    # >>> SOLUTION
    before = dict(old)  # name -> price, built once in O(n): every later question is one lookup
    after = dict(new)
    added = sorted(set(after) - set(before))  # difference: in today's names, not in yesterday's
    removed = sorted(set(before) - set(after))
    in_both = set(before) & set(after)  # intersection
    changed = sorted(name for name in in_both if before[name] != after[name])
    return added, removed, changed  # sorted(...) because a set has no order to rely on
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + m) on average to build the dicts and the three groups, then O(k log k) to sort a group of
#   k names. O(n + m) extra space.
# The twist: one structure is not enough. The sets answer "which names?" (difference and intersection), the
#   dicts answer "what price?" for a name. Deciding which question goes to which structure is the exercise.
# The slow version loops over `new` and searches `old` for each name. It is correct, and on two lists of
#   60 000 entries it can make 3 600 000 000 comparisons.
# Shorter spellings worth knowing: `after.keys() - before.keys()` works without `set(...)`, because the keys
#   of a dict already behave like a set. A version without any set also works:
#   `sorted(name for name in after if name not in before)`; `in` on a dict is O(1) on average.
# Forgetting `sorted` is the usual bug: the answer is right, the order changes from run to run, and a test
#   passes on one run and fails on the next.
# Follow-ups: also report the old and the new price of every changed name (return tuples); the same question
#   for two lists that are too big for memory but sorted by name (walk both with two positions, no table).
# <<< HIDE
