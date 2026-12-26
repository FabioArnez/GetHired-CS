"""lten03 · What Does Every Basket Cost?  (easy · 8 min)

Lesson: Gather and scatter (learn/18_tensors)
Kind: complete the missing lines.

Problem
-------
Every customer of a wholesaler has prices of their own: `prices` has shape (customers, articles), and `prices[c, a]` is
what customer c pays for one piece of article a.

Every customer has a basket with the same number of places. `baskets` has shape (customers, places) and holds article
numbers (int64). `amounts` has the same shape and says how many pieces of that article are in the place. A place that is
not used holds article 0 and the amount 0. The same article may lie in several places.

Return two tensors:

  * `piece`, shape (customers, places): the price of one piece of the article in each place, for this customer;
  * `total`, shape (customers,): what each customer pays for the whole basket.

Examples
--------
    prices  = [[2.0, 5.0, 1.0, 4.0],          2 customers, 4 articles
               [3.0, 4.0, 2.0, 6.0]]
    baskets = [[3, 1, 3], [2, 0, 0]]          3 places
    amounts = [[1, 2, 1], [5, 1, 0]]

    basket_cost(prices, baskets, amounts)
        ->  piece  [[4.0, 5.0, 4.0], [2.0, 3.0, 3.0]]
            total  [18.0, 13.0]

Constraints
-----------
Do not loop over customers or places.

Aim for
-------
One `gather` and one sum. Say the shape of each before you run it.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Each cell of `piece` knows where to look: in the row of its own customer, at the article number in `baskets`.",
    "The number in `baskets` replaces the position along the axis of the articles. Which axis of `prices` is that?",
    "`prices.gather(1, baskets)` has the shape of `baskets`.",
    "Multiply cell by cell with `amounts`. The places have to disappear, the customers stay: sum along dim 1.",
]
# <<< HIDE


def basket_cost(
    prices: torch.Tensor, baskets: torch.Tensor, amounts: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor]:
    # 1. look up the price of the article in every place, in the customer's own row
    # >>> SOLUTION
    piece = prices.gather(1, baskets)  # (customers, places)
    # <<< SOLUTION
    # 2. price times amount, added up over the places of each basket
    # >>> SOLUTION
    total = (piece * amounts).sum(dim=1)  # (customers,)
    # <<< SOLUTION
    return piece, total


# >>> HIDE
# Notes
# -----
# Complexity: O(customers * places), however many articles there are.
# `prices[baskets]` is the lookup that works when all customers pay the same, with prices of shape (articles,). Here the
#   first axis of `prices` is the customer, so the article numbers would be read as customer numbers: an error if they
#   are too large, a tensor of shape (customers, places, articles) of nonsense if they are not.
# The twist: the unused places. They look up a real price (that of article 0), because every cell of the index must name
#   a position that exists. The amount 0 makes the price harmless. "Look up something, then cancel it" is the usual way
#   to treat gaps in an index.
# <<< HIDE
