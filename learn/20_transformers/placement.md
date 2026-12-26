Questions for the placement check: can the learner carry out a masked lookup, and do they know what a cache stores?

::: predict
What are the two lines? Write the result as a list, `[1.0, 2.0]`.

```python
import torch

scores = torch.tensor([[1.0, 1.0, 5.0, 1.0], [3.0, 3.0, 3.0, 9.0]])   # (queries, keys)
allowed = torch.tensor([[True, True, False, True], [True, False, True, False]])
values = torch.tensor([2.0, 4.0, 10.0, 6.0])                          # one number per key
shares = scores.masked_fill(~allowed, float("-inf")).softmax(dim=1)
print(tuple(shares.shape))
print([round(v, 2) for v in (shares @ values).tolist()])
```

Every query has its row of shares: `(2, 4)`. The first query may see keys 0, 1 and 3 with equal scores, so it gets the mean
of 2, 4 and 6. The second sees keys 0 and 2, again with equal scores, and gets the mean of 2 and 10. The result is
`[4.0, 6.0]`. Minus infinity takes a key out of the sum, however high its score was.
:::

::: quiz
A language model writes a text token by token and keeps the keys and values of all earlier positions. What does one
attention layer do for token number 501?

- [ ] It computes queries, keys and values for all 501 positions, and the table of 501 * 501 scores :: That is the work without a store. What about the first 500 positions has changed since the last step?
- [x] It computes one query, one key and one value, and compares the query with 501 keys :: Earlier positions only look back, so nothing in them changes. Only the new position has to look.
- [ ] It computes one query and compares it with the key of token 500 only :: The new token may look at everything before it. For that reason the keys are kept.
- [ ] It does the same amount of work as for token number 1 :: One new query, key and value in both cases, that is true. But with how many keys is the query compared?
:::
