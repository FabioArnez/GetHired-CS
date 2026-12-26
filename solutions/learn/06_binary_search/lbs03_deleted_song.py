"""lbs03 · The Deleted Song  (easy · 8 min)

Lesson: Not plainly sorted: which half can go? (learn/06_binary_search)
Kind: complete the missing lines. The loop is given.

Problem
-------
`before` is a playlist: a list of song ids, all different, in the order in which the songs are played. The ids
are in no particular order. `after` is the same playlist after exactly one song was deleted. The other songs
kept their order.

Return the position in `before` of the song that was deleted.

Nothing here is sorted, and still one look at position `mid` of both lists proves in which half the deletion
happened. Find that question.

Examples
--------
    deleted_position([7, 3, 9, 4], [7, 3, 4])   ->  2     (the 9 is gone)
    deleted_position([7, 3, 9, 4], [3, 9, 4])   ->  0
    deleted_position([7, 3, 9, 4], [7, 3, 9])   ->  3     (the last song is gone)
    deleted_position([5], [])                   ->  0

Aim for
-------
O(log n) time, O(1) extra space: read about 2 * log2(n) ids, not all of them.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Write `after` under `before` for the first example. Up to the deleted song the two lists show the same "
    "id at the same position. What do they show from there on?",
    "From the deleted song onwards, `after` is shifted by one position, and all ids are different, so the two "
    "lists disagree at every position from there on. 'Do the lists disagree at position i?' runs no, ..., no, "
    "yes, ..., yes.",
    "Part 1: the answer is a position of `before`, from 0 to len(before) - 1, which is len(after). Start with "
    "`lo, hi = 0, len(after)`: then mid is always a valid position of both lists.",
    "Part 2 and 3: `if before[mid] == after[mid]: lo = mid + 1` (still in step, the deletion is to the right), "
    "`else: hi = mid` (out of step already, the deletion is at mid or to its left).",
]
# <<< HIDE


def deleted_position(before: list[int], after: list[int]) -> int:
    # 1. Name what you are looking for: the position in `before` of the deleted song. Give `lo` and `hi` their
    #    starting values, so that the answer is one of the positions from lo to hi, both included.
    # >>> SOLUTION
    lo, hi = 0, len(after)
    # <<< SOLUTION
    while lo < hi:
        mid = (lo + hi) // 2
        # 2. The question at mid: look at before[mid] and after[mid], and at nothing else.
        # 3. Keep the half that must contain the deletion. Whichever branch runs, the range must get smaller.
        # >>> SOLUTION
        if before[mid] == after[mid]:
            lo = mid + 1  # the lists are still in step here: the deletion is to the right of mid
        else:
            hi = mid  # out of step already: the deletion is at mid or to its left
        # <<< SOLUTION
    return lo  # 4. lo == hi: the first position where the lists disagree, or the last position of `before`


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time, O(1) space. Each round reads one id of each list.
# The property that makes the question exist: the two lists agree at every position before the deletion, and
#   from the deletion onwards `after[i]` is `before[i + 1]`. The ids are all different, so the lists disagree at
#   every one of those positions. "Do they disagree at i?" switches once, and its first yes is the answer.
# Why the ids must be different: with [1, 2, 3, 3, 4] and the 2 deleted, the lists are [1, 2, 3, 3, 4] and
#   [1, 3, 3, 4]. They disagree at position 1, agree again at position 2 (3 and 3) and disagree at position 3.
#   The answers switch more than once, and a look at mid proves nothing.
# The range: the largest candidate is len(after), the last position of `before`. It has no partner in `after`,
#   and it is never read, because mid is always smaller than hi. It is the answer when the lists agree
#   everywhere, exactly like `n` in the boundary template.
# The slow way is a scan for the first position where the lists differ: O(n).
# <<< HIDE
