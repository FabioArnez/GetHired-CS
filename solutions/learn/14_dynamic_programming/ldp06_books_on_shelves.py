"""ldp06 · Books on Shelves  (medium · 15 min)

Lesson: Every earlier position: best ending here, and splitting a sequence (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
Books go into a bookcase in the order of the list `books`, where `books[i] = (thickness, height)`. Every shelf
is `width` wide: the thicknesses of the books on one shelf may add up to at most `width`. The first shelf takes
the first few books, the next shelf the books that follow, and so on, so every shelf holds a run of
consecutive books. A shelf is as high as its tallest book.

Return the smallest possible height of the bookcase: the heights of its shelves added up. No single book is
thicker than `width`. With no books the height is 0.

Examples
--------
    lowest_bookcase([(1, 3), (2, 4), (3, 2)], 6)                ->  4    all three on one shelf
    lowest_bookcase([(1, 3), (2, 4), (3, 2)], 5)                ->  6    [3, 4] and [2]; [3] and [4, 2] costs 7
    lowest_bookcase([(2, 1), (2, 7), (2, 7), (2, 1)], 4)        ->  9    [1], [7, 7], [1]
                                                                         (filling every shelf gives 7 + 7 = 14)
    lowest_bookcase([], 5)                                      ->  0

Constraints
-----------
0 <= len(books) <= 2000. 1 <= thickness <= width <= 1000. 1 <= height <= 1000.

Aim for
-------
O(n * b) time, where b is the largest number of books that fit on one shelf (at most O(n^2)), and O(n) space.
Trying every way to cut the row is O(2^n).

Similar: LeetCode 1105
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Cut the row into shelves: ask the question for every prefix. `cost[i]` is the lowest bookcase for the "
    "first i books, and `cost[0] = 0`.",
    "Look at the LAST shelf of the first i books. It holds the books j to i - 1 for some j, and the books "
    "before it are a shorter prefix, whose answer `cost[j]` is in the table already.",
    "Walk j from i - 1 downwards and keep two running values for the last shelf: the thickness used so far and "
    "the tallest book so far. Stop (`break`) as soon as the thickness is more than `width`.",
    "Inside that loop: `cost[i] = min(cost[i], cost[j] + tallest)`. Start every `cost[i]` at `float('inf')` "
    "and return `cost[n]`.",
]
# <<< HIDE


def lowest_bookcase(books: list[tuple[int, int]], width: int) -> int:
    # >>> SOLUTION
    n = len(books)
    # cost[i]: the lowest bookcase for the first i books. cost[0] = 0: no books, no shelf.
    cost: list[float] = [0] + [float("inf")] * n
    for i in range(1, n + 1):
        used = 0  # thickness on the last shelf
        tallest = 0  # its tallest book
        for j in range(i - 1, -1, -1):  # the last shelf holds the books j .. i - 1
            used += books[j][0]
            if used > width:
                break  # book j does not fit any more, and neither does a longer shelf
            tallest = max(tallest, books[j][1])
            cost[i] = min(cost[i], cost[j] + tallest)
    return int(cost[n])
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * b) time (b = books per shelf at most), O(n) space.
# The twist against the vans of the lesson: the limit on a piece is a running total (thickness), not a count,
#   so the inner loop cannot know in advance how far back it may go. It walks back and stops with `break`.
# The cell reads cost[j] for every place j where the last shelf could begin. cost[0] = 0 is the case "the last
#   shelf holds all of the first i books": without that cell this case would need a line of its own.
# Why not greedy: "put a book on the current shelf whenever it fits" gives 14 on the third example. A thin low
#   book that could share a shelf with a tall one is sometimes better left alone, so that two tall books share.
# cost[i] is never infinite at the end of round i, because a single book always fits on a shelf.
# Follow-up an interviewer may ask: return the shelves themselves. Remember in start[i] the j that gave
#   cost[i], then walk back from n: the last shelf is books start[n] .. n - 1, the one before ends at start[n].
# Similar: LeetCode 1105.
# <<< HIDE
