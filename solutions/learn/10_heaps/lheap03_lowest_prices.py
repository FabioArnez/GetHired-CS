"""lheap03 · The k Lowest Prices, With Their Shops  (easy · 8 min)

Lesson: Heap techniques: the best k, and the next of many (learn/10_heaps)
Kind: complete the missing lines. The loop is given.

Problem
-------
A price feed delivers quotes for one product, one after another: `quotes` is a list of `(shop, price)` pairs
in order of arrival. Return the `k` best quotes as a list of `(shop, price)` pairs, best first.

A quote is better than another if its price is lower. Of two quotes with the same price, the one that arrived
earlier is better. If there are fewer than `k` quotes, return all of them, best first.

The feed can be far longer than `k`, so keep only the best `k` quotes seen so far, in a heap whose top is the
WORST of them. `heapq` puts the smallest tuple on top, so each entry has to be a tuple that is smallest for the
worst quote. Working out that tuple is the first of the three missing parts.

Examples
--------
    lowest_prices([("Ada", 30), ("Bo", 20), ("Cy", 50), ("Di", 10)], 2)  ->  [("Di", 10), ("Bo", 20)]
    lowest_prices([("Zed", 7), ("Amy", 7), ("Lu", 7)], 2)                ->  [("Zed", 7), ("Amy", 7)]
        three quotes at the same price: the two that arrived first are kept, in order of arrival
    lowest_prices([("Ada", 30), ("Bo", 20)], 5)                          ->  [("Bo", 20), ("Ada", 30)]

Constraints
-----------
1 <= k. 0 <= len(quotes) <= 10^6. Prices are integers. Shop names are strings and may repeat.

Aim for
-------
O(n log k) time and O(k) extra space: one comparison with the top of the heap for each quote.
"""

from __future__ import annotations

import heapq

# >>> HIDE
HINTS = [
    "Step 1: the top of a `heapq` heap is the smallest tuple. The worst kept quote has the highest price, so "
    "the price must go in negated. Among equal prices the worst is the latest arrival, so the arrival number "
    "goes in negated as well.",
    "Step 1 is `entry = (-price, -arrival, shop)`. The arrival number is different for every quote, so two "
    "entries never tie on their first two elements and the shop names are never compared.",
    "Step 2 is `heapq.heappush(heap, entry)`.",
    "Step 3: a better quote is a LARGER entry, because everything is negated. So the test is "
    "`if entry > heap[0]:`, and then `heapq.heapreplace(heap, entry)` removes the worst and lets the new one in.",
]
# <<< HIDE


def lowest_prices(quotes: list[tuple[str, int]], k: int) -> list[tuple[str, int]]:
    heap: list[tuple[int, int, str]] = []  # at most k entries; heap[0] is the WORST quote that is kept
    for arrival, (shop, price) in enumerate(quotes):
        # 1. Build the heap entry for this quote: a tuple that is smallest for the worst quote
        #    (the highest price and, among equal prices, the latest arrival). The shop goes last.
        # >>> SOLUTION
        entry = (-price, -arrival, shop)
        # <<< SOLUTION
        if len(heap) < k:
            # 2. Fill: fewer than k quotes are kept, so this one gets in.
            # >>> SOLUTION
            heapq.heappush(heap, entry)
            # <<< SOLUTION
        else:
            # 3. Challenge the top: if this quote is better than the worst kept quote, it takes its place.
            #    Otherwise it is forgotten.
            # >>> SOLUTION
            if entry > heap[0]:
                heapq.heapreplace(heap, entry)
            # <<< SOLUTION
    kept = sorted(heap, reverse=True)  # best first: the largest entry is the lowest price, earliest arrival
    return [(shop, -negated_price) for negated_price, _, shop in kept]


# >>> HIDE
# Notes
# -----
# Complexity: each quote costs one comparison with heap[0], and a heapreplace of O(log k) when it wins:
#   O(n log k) time at worst. The heap never holds more than k entries: O(k) extra space. The final sort of k
#   entries is O(k log k).
# The twist compared with the lesson's example: the lesson kept the k LARGEST numbers, so the worst kept item
#   was the smallest and a plain min-heap had it on top. Here the best quotes are the CHEAPEST, so the worst
#   kept quote is the most expensive one, and `heapq` only puts it on top if the price is negated. The rule
#   never changes: the top is the worst of the best.
# Two negations, for two reasons. `-price`: the highest price must be the smallest tuple. `-arrival`: among
#   equal prices the latest arrival is the worst, so it must be the smaller tuple. With `+arrival` the earliest
#   quote would sit on top and be thrown out first.
# The arrival number also keeps Python from comparing shop names, which would otherwise decide ties
#   alphabetically. If the last element were something that cannot be compared (a dict, an object), a tie
#   without the arrival number would raise TypeError.
# `entry > heap[0]`, not `>=`: an equal entry cannot occur (the arrival numbers differ), and a quote that is
#   merely as cheap as the worst kept one arrived later, so it loses.
# When sorting is the better tool: if all quotes are in a list and the question is asked once,
#   `sorted(quotes, key=lambda q: q[1])[:k]` is one line (and stable, so equal prices stay in arrival order).
#   The heap earns its place when the feed does not end, or does not fit in memory.
# <<< HIDE
