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

# >>> HIDE
HINTS = [
    "This is a 'next' question, so an item learns its answer when it is popped. Which waiting items does the "
    "new price x answer? Those that cost x or more.",
    "Step 2: `while stack and prices[stack[-1]] >= x:`. The `>=` matters: an equal price gives a discount too.",
    "Inside the loop: `i = stack.pop()` and then `final[i] = prices[i] - x`. The position says where to write, "
    "and `prices[i]` gives the price of the item that waited.",
    "Step 3 is `stack.append(j)`: push the position, after the loop, so that x never answers itself.",
]
# <<< HIDE


def final_prices(prices: list[int]) -> list[int]:
    final = list(prices)  # 4. what is left on the stack at the end has no answer: it keeps its full price
    stack: list[int] = []  # positions of the items that still wait for a price that is the same or lower
    for j, x in enumerate(prices):  # 1. walk the input once
        # 2. Answer the waiting items: while the item on top of the stack costs x or more, pop its position
        #    and take x off the price that its customer pays.
        # >>> SOLUTION
        while stack and prices[stack[-1]] >= x:
            i = stack.pop()
            final[i] = prices[i] - x
        # <<< SOLUTION
        # 3. Then wait yourself: item j now waits for its own discount.
        # >>> SOLUTION
        stack.append(j)
        # <<< SOLUTION
    return final


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. Each position is pushed once and popped at most once, so the `while` loop runs at
#   most n times in total over the whole pass. O(n) space, reached when the prices only rise.
# The twist, compared with the lesson's next greater value: two switches at once. "Cheaper" flips the
#   comparison, and "the same or less" makes it `>=` where a strict question would have `>`.
# Check the choice with the rule from the lesson: pop exactly the items that x answers. With `>` the first 5
#   of [5, 5] would stay on the stack and keep its full price.
# The waiting prices rise from the bottom of the stack to the top: an item only stays if it is cheaper than
#   the arrival, and the arrival goes on top of it.
# Positions, not prices, are on the stack: the pop must tell you which entry of `final` to change.
# The slow way: for each item, scan to the right. That is O(n^2) when the prices only rise.
# <<< HIDE
