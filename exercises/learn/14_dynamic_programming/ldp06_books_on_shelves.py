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


def lowest_bookcase(books: list[tuple[int, int]], width: int) -> int:
    # TODO: your code here
    raise NotImplementedError
