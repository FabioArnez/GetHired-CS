"""ldp10 · Sell From Either End  (medium · 15 min)

Lesson: Harder tables: three choices, ranges, and reading the answer back (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
A shelf holds cheeses in a row, and `prices[i]` is the base price of the cheese at position `i`. Every week you
sell exactly one cheese, and you can reach only the two ends of the row: you take the cheese that is at the left
end or the one that is at the right end of what is still on the shelf. The cheeses ripen, so a cheese sold in
week `w` brings `w` times its base price. The first sale is in week 1, the next one in week 2, and so on until
the shelf is empty.

Return the largest total that can be earned. An empty shelf earns 0.

Examples
--------
    best_sale([3, 1, 2])     ->  13     sell the 2, then the 1, then the 3:  1*2 + 2*1 + 3*3
    best_sale([4, 1, 5, 3])  ->  35     sell 4, 1, 3, 5:  1*4 + 2*1 + 3*3 + 4*5
                                        (always selling the cheaper end first gives only 34)
    best_sale([5, 5])        ->  15     1*5 + 2*5
    best_sale([7])           ->  7
    best_sale([])            ->  0

Constraints
-----------
0 <= len(prices) <= 400, 1 <= prices[i] <= 1000.

Aim for
-------
O(n^2) time and space: one cell for every stretch of the shelf. Trying every order of sales is O(2^n).
"""

from __future__ import annotations


def best_sale(prices: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
