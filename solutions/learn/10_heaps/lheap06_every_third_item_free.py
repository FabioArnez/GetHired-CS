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

# >>> HIDE
import heapq

HINTS = [
    "At every moment the basket is split into two groups: the free items, which are the cheapest, and the paid ones. "
    "Which single item of each group can be the next one to change sides?",
    "The dearest free item and the cheapest paid item face each other at the border. So keep the free prices in a "
    "max-heap (negated) and the paid prices in a min-heap.",
    "For every price: compare it with the dearest free item and push it into its group. Then the free group must "
    "hold exactly `n // 3` items: if it has one too few or one too many, move the item at the border across.",
    "Do not add up the paid group each time. Keep its sum in a variable: add a price that enters the paid group or "
    "crosses into it, and subtract a price that leaves it.",
]
# <<< HIDE


def amounts_to_pay(prices: list[int]) -> list[int]:
    # >>> SOLUTION
    free: list[int] = []  # the lower group, a max-heap: prices NEGATED, so -free[0] is the dearest free item
    paid: list[int] = []  # the upper group, a min-heap: paid[0] is the cheapest item that is paid
    to_pay = 0  # always the sum of `paid`
    amounts: list[int] = []
    for n, price in enumerate(prices, start=1):
        # 1. enter on the right side of the border
        if free and price < -free[0]:
            heapq.heappush(free, -price)
        else:
            heapq.heappush(paid, price)
            to_pay += price
        # 2. repair the sizes: at most one item is on the wrong side
        if len(free) < n // 3:
            cheapest = heapq.heappop(paid)
            to_pay -= cheapest
            heapq.heappush(free, -cheapest)
        elif len(free) > n // 3:
            dearest = -heapq.heappop(free)
            heapq.heappush(paid, dearest)
            to_pay += dearest
        amounts.append(to_pay)  # 3. the sum is up to date
    return amounts
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: at most three heap operations per item, so O(log n) per item and O(n log n) in total. O(n) memory.
# The first twist: the question is about a SUM, not about the item at the border. The sum of a group changes only
#   when an item enters it or crosses the border, so one variable keeps it up to date in O(1).
# The second twist: the size rule belongs to the LOWER group here (`n // 3` free items), so the new price is compared
#   with the top of the max-heap. Comparing with `paid[0]` works as well, if you take care of an empty heap.
# The invariants, true after every item: every free price <= every paid price; `len(free) == n // 3`; `to_pay` is
#   the sum of `paid`. Say them aloud before you write the loop: each line of it repairs one of the three.
# Why at most one item crosses: n grows by one, so `n // 3` grows by 0 or 1, and the new price adds one item to one
#   group. The free group is off by one at the most.
# Equal prices: a price equal to the dearest free one goes to the paid side. Which of two equal items is free makes
#   no difference to the sum.
# Common bug: pushing the new price into whichever group is short of items, without comparing. An expensive item can
#   then end up free while a cheaper one is paid.
# Common bug: updating `to_pay` when a price enters, and forgetting it when an item crosses.
# Alternative: one sorted list with `bisect.insort`. Finding the place is O(log n) but making room for the item is
#   O(n) per scan. For a real basket nobody would notice; for 10^5 items the heaps are the safer promise.
# <<< HIDE
