Questions for the placement check: does the learner already read shapes through a reduction, a new axis and a mask, and
do they know what an index array does with repeated positions?

::: predict
Three shapes, one per line.

```python
import numpy as np

x = np.arange(24).reshape(4, 6)
m = x.mean(axis=1)
print(m.shape)
print((m - m[:, None]).shape)
print(x[x > 20].shape)
```

The mean along axis 1 removes the 6 and leaves (4,). `m[:, None]` has shape (4, 1), and against (4,) both stretch:
(4, 4). The mask picks the numbers 21, 22 and 23, and picked numbers always come out as one flat row: (3,).
:::

::: quiz
`page` is an array of one million integers from 0 to 49: the page that each visitor opened. Which code gives the number
of visits for every page?

- [ ] `counts = np.zeros(50)`, then `counts[page] += 1` :: A position that occurs many times in the index is written once, with the same value each time. Every page that was visited ends at 1.
- [ ] `np.unique(page)` :: That lists which pages occur. How often each of them occurs has to be asked for separately.
- [x] `np.bincount(page, minlength=50)` :: Entry k is the number of times k occurs in `page`, and `minlength` keeps a place for pages at the end that nobody opened.
- [ ] `page.reshape(50, -1).sum(axis=1)` :: The reshape cuts the visits into 50 equal stretches in order of arrival. The visits to one page do not stand together.
:::
