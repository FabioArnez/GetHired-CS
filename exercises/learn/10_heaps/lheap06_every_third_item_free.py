"""lheap06 · Every Third Item Is Free  (medium · 15 min)

Lesson: Two heaps facing each other (learn/10_heaps)
Kind: write it yourself.

Problem
-------
A shop gives a discount: with n items in the basket, the `n // 3` cheapest of them are free. The items are
scanned one after another, and `prices` holds their prices in that order. After every scan the register shows the
amount to pay for the basket so far: the sum of all the prices that are not free.

Return the list of the amounts shown, one per item.

Note that an item can be free for a while and has to be paid again later, or the other way round.

Examples
--------
    amounts_to_pay([5, 8, 2, 1, 9, 4])  ->  [5, 13, 13, 15, 24, 26]
        3 items: the 2 is free, 5 + 8 = 13. 4 items: only one is free, now the 1, so 5 + 8 + 2 = 15.
        6 items: two are free, the 1 and the 2, so 5 + 8 + 9 + 4 = 26.
    amounts_to_pay([4, 4, 4])           ->  [4, 8, 8]
    amounts_to_pay([7])                 ->  [7]
    amounts_to_pay([])                  ->  []

Constraints
-----------
0 <= len(prices) <= 10^5. Prices are integers, at least 0, and may repeat.

Aim for
-------
O(log n) time per item, O(n log n) in total. Do not sort the basket, and do not add it up, after every scan.
"""

from __future__ import annotations


def amounts_to_pay(prices: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
