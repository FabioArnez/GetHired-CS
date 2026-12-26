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


def deleted_position(before: list[int], after: list[int]) -> int:
    # 1. Name what you are looking for: the position in `before` of the deleted song. Give `lo` and `hi` their
    #    starting values, so that the answer is one of the positions from lo to hi, both included.
    # TODO: your code here
    raise NotImplementedError
    while lo < hi:
        mid = (lo + hi) // 2
        # 2. The question at mid: look at before[mid] and after[mid], and at nothing else.
        # 3. Keep the half that must contain the deletion. Whichever branch runs, the range must get smaller.
        # TODO: your code here
        raise NotImplementedError
    return lo  # 4. lo == hi: the first position where the lists disagree, or the last position of `before`
