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

# >>> HIDE
HINTS = [
    "`money[shop] += earned` would lose every sale but one of each shop. Which function adds up values per label?",
    "`np.bincount(shop, weights=earned)` does. How do you make sure that the last shops get an entry when they sold "
    "nothing?",
    "`sold` is the same call with `weights=units`: units have to be added up, not sales counted.",
    "Divide by `np.maximum(sold, 1)`: only the zeros change, and 0 / 1 is 0.",
]
# <<< HIDE


def sales_per_shop(
    shop: np.ndarray, units: np.ndarray, price: np.ndarray, n_shops: int
) -> tuple[np.ndarray, np.ndarray]:
    earned = units * price  # (sales,): what each sale brought in
    # 1. `money` and `sold`: the money earned and the units sold by each shop, both of shape (n_shops,)
    # >>> SOLUTION
    money = np.bincount(shop, weights=earned, minlength=n_shops)
    sold = np.bincount(shop, weights=units, minlength=n_shops)
    # <<< SOLUTION
    # 2. `mean_price`: money per unit, 0 for a shop without sales, and never a division by zero
    # >>> SOLUTION
    mean_price = money / np.maximum(sold, 1)
    # <<< SOLUTION
    return money, mean_price


# >>> HIDE
# Notes
# -----
# Complexity: O(sales + n_shops) time, O(sales) memory for `earned`.
# The twist: this mean is weighted. The denominator is the number of UNITS, a sum per group, and not the number of sales.
#   np.bincount(shop) would count sales, and the mean of the prices would treat a sale of 100 units like a sale of 1.
# np.maximum(sold, 1) is exact here because units are whole numbers of at least 1, so a shop with sales has sold >= 1. If the
#   weights can be fractions (0.2 of a unit), it would spoil small sums: compare with 0 instead,
#   money / np.where(sold > 0, sold, 1).
# np.maximum is element by element; np.max(sold, 1) is a reduction along axis 1 and raises an error here.
# With np.add.at: money = np.zeros(n_shops); np.add.at(money, shop, earned).
# <<< HIDE
