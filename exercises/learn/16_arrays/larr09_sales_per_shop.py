"""larr09 · Sales per Shop  (easy · 10 min)

Lesson: Sums and means per group (learn/16_arrays)
Kind: complete the missing lines.

Problem
-------
Every sale is one entry in three arrays of the same length: `shop[i]` is the number of the shop, `units[i]` how many
units were sold, and `price[i]` the price of one unit in that sale. There are `n_shops` shops, numbered from 0, and some
of them may not have sold anything.

Return two float arrays of shape (n_shops,):

* `money`: what each shop earned in all (units times price, added up over its sales);
* `mean_price`: what each shop earned per unit sold, that is, its money divided by its number of units. A shop
  without sales gets 0.

No NumPy warning may appear.

Examples
--------
    shop  = [2, 0, 2]
    units = [1, 4, 3]
    price = [10., 5., 6.]

    sales_per_shop(shop, units, price, 4)
        ->  money       [20., 0., 28., 0.]
            mean_price  [5.,  0., 7.,  0.]        (shop 2: 28 for 4 units)

Shapes
------
    shop, units (sales,) int;  price (sales,) float;  units are at least 1, prices at least 0

Aim for
-------
No Python loop. O(sales + n_shops) time.
"""

from __future__ import annotations

import numpy as np


def sales_per_shop(
    shop: np.ndarray, units: np.ndarray, price: np.ndarray, n_shops: int
) -> tuple[np.ndarray, np.ndarray]:
    earned = units * price  # (sales,): what each sale brought in
    # 1. `money` and `sold`: the money earned and the units sold by each shop, both of shape (n_shops,)
    # TODO: your code here
    raise NotImplementedError
    # 2. `mean_price`: money per unit, 0 for a shop without sales, and never a division by zero
    # TODO: your code here
    raise NotImplementedError
    return money, mean_price
