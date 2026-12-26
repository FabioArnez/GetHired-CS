"""lstk03 · A Discount From the Next Cheaper Item  (easy · 10 min)

Lesson: A stack kept in order: the next greater value (learn/05_stacks_queues)
Kind: complete the missing lines. The loop is given.

Problem
-------
The items of a shop stand in a row, and `prices[i]` is the price of item `i`. Every item is sold with a
discount. To find the discount of an item, look to its right for the first item that costs the same or less:
the price of that item is the discount. An item with no such item to its right is sold at its full price.

Return the list of the prices that the customers pay.

Examples
--------
    final_prices([8, 4, 6, 2, 3])  ->  [4, 2, 4, 2, 3]
        8 - 4, 4 - 2 and 6 - 2. Nothing to the right of the 2 costs 2 or less, and 3 is the last item.
    final_prices([5, 5])           ->  [0, 5]       (an equal price counts)
    final_prices([1, 2, 3])        ->  [1, 2, 3]    (the prices only rise: nobody gets a discount)
    final_prices([])               ->  []

Aim for
-------
O(n) time and O(n) extra space, one pass. The stack holds positions, so that you know where to write.

Similar: LeetCode 1475
"""

from __future__ import annotations


def final_prices(prices: list[int]) -> list[int]:
    final = list(prices)  # 4. what is left on the stack at the end has no answer: it keeps its full price
    stack: list[int] = []  # positions of the items that still wait for a price that is the same or lower
    for j, x in enumerate(prices):  # 1. walk the input once
        # 2. Answer the waiting items: while the item on top of the stack costs x or more, pop its position
        #    and take x off the price that its customer pays.
        # TODO: your code here
        raise NotImplementedError
        # 3. Then wait yourself: item j now waits for its own discount.
        # TODO: your code here
        raise NotImplementedError
    return final
