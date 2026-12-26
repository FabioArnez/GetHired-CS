"""ldp03 · Ways to Pack a Rucksack  (easy · 10 min)

Lesson: A table over amounts: take it or leave it (learn/14_dynamic_programming)
Kind: complete the missing lines. The loop over the items is given.

Problem
-------
A rucksack carries at most `room` kilograms, and `weights` lists the weights of the items on the table, all
whole numbers of at least 1 kg. Each item can be packed once or left behind. Return the number of different
ways to choose items so that the chosen ones weigh at most `room` together.

Choosing nothing counts as one way, and two items of the same weight are still two different items.

Examples
--------
    count_packings([3, 4, 2], 6)   ->  6    nothing, {3}, {4}, {2}, {3, 2}, {4, 2}
    count_packings([3, 4, 2], 9)   ->  8    all 2 * 2 * 2 choices fit
    count_packings([5, 5], 5)      ->  3    nothing, the first 5, the second 5
    count_packings([7], 6)         ->  1    only "nothing"
    count_packings([], 4)          ->  1

Constraints
-----------
0 <= len(weights) <= 100, 1 <= weights[i] <= 1000, 0 <= room <= 5000.

Aim for
-------
O(len(weights) * room) time and O(room) extra space: one row over the amounts. The lesson on recursion that
branches counted the same thing with a tree of up to 2^n calls.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Before any item is handled, how many ways are there to pack a rucksack of capacity c? One for every c: "
    "pack nothing. That is the row to start with.",
    "For one item of weight w, a cell combines two cases. Leave it: the count the cell already holds. Take it: "
    "the count of the cell w places to the left. Counting adds the two, so the line is ways[c] += ways[c - w].",
    "ways[c - w] must still be the count from before this item, or the item is packed twice. Which cells has "
    "the loop not touched yet when it walks from room down to w?",
    "for c in range(room, w - 1, -1): ways[c] += ways[c - w]",
]
# <<< HIDE


def count_packings(weights: list[int], room: int) -> int:
    # 1. what a cell means: ways[c] is the number of ways to choose among the items handled so far
    #    so that the chosen ones weigh at most c kilograms together.
    # 3. where it starts: build the list `ways` as the row for "no item handled yet", with one cell for
    #    every capacity from 0 to room.
    # >>> SOLUTION
    ways = [1] * (room + 1)  # with no items there is one way for every capacity: choose nothing
    # <<< SOLUTION
    for w in weights:  # one item after the other
        # 2. which cells it needs, and 4. the order: for every capacity c that the item fits into, combine
        #    "leave it" (the count the cell holds) with "take it" (the count of the cell w places to the
        #    left, as it was before this item). Walk the capacities in the direction that keeps it so.
        # >>> SOLUTION
        for c in range(room, w - 1, -1):  # downwards: ways[c - w] does not contain this item yet
            ways[c] += ways[c - w]
        # <<< SOLUTION
    return ways[room]  # 5. where the answer is: all items, the full capacity


# >>> HIDE
# Notes
# -----
# Complexity: O(n * room) time, O(room) space, against up to 2^n calls for the plain recursion.
# The twist: the combining step is a sum, not a max, and the row starts with ones. "At most c" is what makes
#   the first row all ones: the empty choice fits into every capacity. (For "exactly c" the row would start
#   as 1 followed by zeros.)
# Direction: walking upwards, ways[c - w] would already include choices that contain this item, and adding it
#   again would count packings that hold the item twice. count_packings([2], 6) would return 4, not 2.
# Capacities below w are not visited: the item does not fit, and "leave it" keeps the count as it is.
# Python's integers do not overflow, which matters here: with 100 light items the count has 31 digits.
# Follow-up: "which packings are they?" Listing them needs the tree of choices again (backtracking); the
#   table only counts.
# <<< HIDE
