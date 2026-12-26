Questions for the placement check: can the learner read a product over named axes, and say what a gradient looks like
when something was stretched on the way forward?

::: predict
What does this print?

```python
import numpy as np

x = np.ones((2, 5, 3))
w = np.ones((3, 5))
out = np.einsum("ijk,kj->i", x, w)
print(out.shape, int(out[0]))
```

Only `i` is kept, and its length is 2, so the shape is `(2,)`. The letters `j` and `k` are missing on the right and are
summed, so every cell adds up 5 * 3 = 15 products of 1 * 1.
:::

::: quiz
`y` has shape (64, 3) and `b` has shape (3,). A loss, one number, is computed from `y + b`. You already have the
gradient of the loss with respect to that sum: an array `g` of shape (64, 3). What is the gradient with respect to `b`?

- [ ] `g` itself, shape (64, 3) :: A gradient has the shape of the thing that is moved. `b` has 3 numbers, so there are 3 answers.
- [ ] The mean of `g` over the rows, shape (3,) :: The shape is right. But when one number of `b` moves, all 64 cells of its column move, and their effects on the loss add up.
- [x] The sum of `g` over the rows, shape (3,) :: Each number of `b` was stretched over 64 rows, so it acts on the loss in 64 places, and the effects add up.
- [ ] Any single row of `g`, shape (3,), as `b` is the same for all rows :: `b` is the same in every row, but the rows of `g` differ, and each is only one part of the effect.
:::
