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


def lowest_prices(quotes: list[tuple[str, int]], k: int) -> list[tuple[str, int]]:
    heap: list[tuple[int, int, str]] = []  # at most k entries; heap[0] is the WORST quote that is kept
    for arrival, (shop, price) in enumerate(quotes):
        # 1. Build the heap entry for this quote: a tuple that is smallest for the worst quote
        #    (the highest price and, among equal prices, the latest arrival). The shop goes last.
        # TODO: your code here
        raise NotImplementedError
        if len(heap) < k:
            # 2. Fill: fewer than k quotes are kept, so this one gets in.
            # TODO: your code here
            raise NotImplementedError
        else:
            # 3. Challenge the top: if this quote is better than the worst kept quote, it takes its place.
            #    Otherwise it is forgotten.
            # TODO: your code here
            raise NotImplementedError
    kept = sorted(heap, reverse=True)  # best first: the largest entry is the lowest price, earliest arrival
    return [(shop, -negated_price) for negated_price, _, shop in kept]
