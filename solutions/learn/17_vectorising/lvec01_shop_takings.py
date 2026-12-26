"""lvec01 · What Does Every Shop Take?  (easy · 8 min)

Lesson: Name the axes: products and einsum (learn/17_vectorising)
Kind: complete the missing lines.

Problem
-------
Every customer always buys the same basket, and goes to several shops. Three tables describe this:

    quantities  (customers, products)   how many of each product are in the customer's basket
    prices      (shops, products)       what one piece of the product costs in the shop
    visits      (customers, shops)      how often the customer buys the basket in the shop

Return an array of shape (shops,): the money that each shop takes from all customers together.

Examples
--------
    quantities = [[2, 1, 0],            2 customers, 3 products
                  [0, 1, 3]]
    prices     = [[1, 5, 2]]            1 shop
    visits     = [[1], [2]]

    basket prices: 2*1 + 1*5 = 7 and 1*5 + 3*2 = 11
    shop_takings(quantities, prices, visits)   ->  [29]       (1 * 7 + 2 * 11)

Constraints
-----------
Every axis has length 1 or more. Do not loop over customers, shops or products.

Aim for
-------
Two array expressions, with the shape of each result in a comment.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Give the axes letters: quantities is `cp`, prices is `sp`, visits is `cs`. Which letters does each result keep?",
    "The price of a basket depends on the customer and the shop, so step 1 keeps c and s. The letter p is summed.",
    "Step 1 is `np.einsum(\"cp,sp->cs\", quantities, prices)`, or `quantities @ prices.T`.",
    "In step 2 both inputs have the axes `cs` and the result has only `s`: multiply cell by cell, sum over c.",
]
# <<< HIDE


def shop_takings(quantities: np.ndarray, prices: np.ndarray, visits: np.ndarray) -> np.ndarray:
    # 1. the price of every customer's basket in every shop: `basket`, shape (customers, shops)
    # >>> SOLUTION
    basket = np.einsum("cp,sp->cs", quantities, prices)  # p is missing on the right: summed
    # <<< SOLUTION
    # 2. count each basket as often as it is bought, add up over the customers, and return shape (shops,)
    # >>> SOLUTION
    return np.einsum("cs,cs->s", basket, visits)  # c and s are matched, c is summed
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: customers * shops * products multiplications for step 1, customers * shops for step 2.
# The twist: the two tables of step 1 share their LAST axis. `quantities @ prices` therefore fails (products meets
#   shops) and `quantities @ prices.T` is right. With letters there is nothing to transpose.
# Step 2 looks like a matrix product and is none: both tables have the same two axes, so it is a product cell by cell
#   and a sum, `(basket * visits).sum(axis=0)`. A matrix product `basket.T @ visits` has shape (shops, shops); the
#   answer is on its diagonal, and everything beside the diagonal is wasted work.
# All in one call: np.einsum("cp,sp,cs->s", quantities, prices, visits). By default that loops over all three letters
#   at once, which is no more work here, because step 1 already needs all three.
# <<< HIDE
