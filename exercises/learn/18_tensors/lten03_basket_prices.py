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


def basket_cost(
    prices: torch.Tensor, baskets: torch.Tensor, amounts: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor]:
    # 1. look up the price of the article in every place, in the customer's own row
    # TODO: your code here
    raise NotImplementedError
    # 2. price times amount, added up over the places of each basket
    # TODO: your code here
    raise NotImplementedError
    return piece, total
