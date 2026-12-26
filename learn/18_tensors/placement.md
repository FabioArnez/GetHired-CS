Questions for the placement check: can the learner follow numbers through a split, a move, a merge and a gather, and do
they know what autograd records?

::: predict
Two lists, one per line.

```python
import torch

x = torch.arange(12).view(2, 6)
y = x.view(2, 3, 2).permute(1, 2, 0).reshape(3, 4)
print(y[0].tolist())
print(y.gather(1, torch.tensor([[3], [0], [1]])).squeeze(1).tolist())
```

After the split, 7 stands at position (1, 0, 1): row 1, first pair, second number. The move puts the pairs first and the
two rows last, so the rows of `x` alternate: `[0, 6, 1, 7]`, then `[2, 8, 3, 9]`, then `[4, 10, 5, 11]`. The gather picks
column 3 of the first row, column 0 of the second and column 1 of the third: `[7, 2, 10]`.
:::

::: quiz
What does `a.grad` hold after these lines?

```python
a = torch.tensor(3.0, requires_grad=True)
b = a * a
c = b.detach() * a
c.backward()
```

- [ ] 27, because `c` is a * a * a and its derivative is 3 * a * a :: That is the answer without `detach()`. What does the record say about where `b.detach()` came from?
- [ ] 6, because `detach()` leaves only the derivative of a * a :: It is the other way round: the path through a * a is the one that was cut.
- [ ] Nothing, because `detach()` cuts `a` out of the calculation :: Only one of the two paths is cut. `a` also stands in the last product directly.
- [x] 9, because the detached factor counts as a fixed number :: For the backward pass `c` is 9 * a. Only the direct path from `a` to `c` was recorded.
:::
