"""lvec01 · What Does Every Shop Take?  (easy · 8 min)

Lesson: Name the axes: products and einsum (learn/17_vectorizing)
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


def shop_takings(quantities: np.ndarray, prices: np.ndarray, visits: np.ndarray) -> np.ndarray:
    # 1. the price of every customer's basket in every shop: `basket`, shape (customers, shops)
    # TODO: your code here
    raise NotImplementedError
    # 2. count each basket as often as it is bought, add up over the customers, and return shape (shops,)
    # TODO: your code here
    raise NotImplementedError
