# NumPy cheat sheet

The call you need, the shape it returns, and the numerically safe version of the formula. Drilled in np01 to np24;
the concepts (broadcasting, views, fancy indexing) are explained in `exercises/02_numpy/README.md`. NumPy 2.x.

```python
import numpy as np
rng = np.random.default_rng(0)       # use a Generator; np.random.seed is the legacy global API
```

## Shape first

Write the shape of every array next to it as a comment (`# (N, D)`) and check it with `x.shape` in **Try it**.
Most NumPy bugs are a silent broadcast between `(N,)` and `(N, 1)`.

**Broadcasting rule:** align shapes from the right; each pair of dimensions must be equal or one of them 1.
`(N, 1, D) - (1, M, D) -> (N, M, D)`; `(N,) - (N, 1) -> (N, N)` (the classic bug).

**Axis rule:** `axis=k` names the axis that **disappears**. For `x` of shape `(N, D)`: `x.sum(axis=0)` → `(D,)`, one
value per column; `x.sum(axis=1)` → `(N,)`, one value per row. `keepdims=True` keeps it as size 1, so the result
broadcasts straight back against `x` (`x - x.mean(1, keepdims=True)`).

| Shape habit | Why |
|---|---|
| `assert x.shape == (N, D), x.shape` at function boundaries | a wrong shape fails where it happens, not three lines later |
| keep vectors as `(N,)`, and make columns explicit with `[:, None]` | mixing `(N,)` and `(N, 1)` is the silent `(N, N)` broadcast |
| reduce with `keepdims=True` when the result is used against the input | no `[:, None]` needed afterwards |
| name axes in comments, `# (B, T, D)`, and in einsum strings | readers (and interviewers) can check every line |

## Create

| Want | Code |
|---|---|
| constants | `np.zeros((n, d))`, `np.ones(n)`, `np.full((n, d), 7.0)`, `np.zeros_like(x)` |
| ranges | `np.arange(0, 1, 0.1)` (excludes the end), `np.linspace(0, 1, 11)` (includes it) |
| identity, diagonal | `np.eye(n)`, `np.diag(v)` (vector to matrix), `np.diag(M)` (matrix to vector) |
| random normal / uniform | `rng.standard_normal((n, d))`, `rng.normal(mu, sigma, size)`, `rng.random(size)`, `rng.uniform(a, b, size)` |
| random integers | `rng.integers(0, k, size)` (excludes `k`) |
| other distributions | `rng.multivariate_normal(mu, S, size)`, `rng.dirichlet(alpha, size)`, `rng.binomial(n, p, size)`, `rng.poisson(lam, size)`, `rng.exponential(scale, size)`, `rng.gumbel(size=size)` |
| sample / shuffle | `rng.choice(n, size=k, replace=False, p=probs)`, `rng.permutation(n)`, `rng.shuffle(x)` (in place) |
| independent random streams | `workers = rng.spawn(4)` (one Generator per worker; never reuse one seed) |
| grid of coordinates | `ys, xs = np.meshgrid(np.arange(H), np.arange(W), indexing="ij")` |
| triangle indices / masks | `np.triu_indices(n, k=1)`, `np.tril(np.ones((n, n), bool))` |
| from Python data | `np.array(list_of_lists, dtype=np.float64)`, `np.asarray(x)` (no copy if already an array) |

## Reshape and combine

| Want | Code |
|---|---|
| add an axis | `x[:, None]` (column), `x[None, :]` (row), `np.expand_dims(x, 0)` |
| remove size-1 axes | `x.squeeze()`, `x.squeeze(axis=1)` |
| reshape | `x.reshape(N, -1)` (`-1` is inferred), `x.ravel()` (view if possible), `x.flatten()` (always a copy) |
| reorder axes | `x.T`, `x.transpose(0, 2, 1)`, `np.swapaxes(x, 1, 2)`, `np.moveaxis(x, -1, 0)` |
| join along an existing axis | `np.concatenate([a, b], axis=0)` |
| join along a new axis | `np.stack([a, b], axis=0)` (shapes must match) |
| rows / columns | `np.vstack`, `np.hstack`, `np.column_stack([x, y])` (1-D inputs become columns) |
| split | `np.split(x, 3, axis=0)` (equal parts), `np.array_split(x, 3)` (unequal allowed) |
| repeat | `np.tile(x, (2, 1))` (whole array), `np.repeat(x, 3, axis=0)` (each element) |
| make the broadcast explicit | `np.broadcast_to(x, (N, D))` (read-only view) |
| patches / windows | `np.lib.stride_tricks.sliding_window_view(x, w, axis=-1)` (np06, np15) |
| reverse, shift circularly | `np.flip(x, axis=0)` (= `x[::-1]`), `np.roll(x, shift=1, axis=-1)` (`out[i] = x[i - 1]`) |
| pad | `np.pad(x, ((0, 0), (1, 2)))`: one `(before, after)` per axis, **first axis first** (the reverse of `F.pad`); `mode="edge"`, `"reflect"` |
| differences | `np.diff(x, axis=0)` → one shorter; `np.diff(x, prepend=0)` keeps the length |

## Reduce

| Want | Code |
|---|---|
| sum / mean over rows, keep the axis | `x.sum(axis=1, keepdims=True)` → `(N, 1)`, broadcasts back against `(N, D)` |
| sample variance | `x.var(ddof=1)`; `np.std` defaults to `ddof=0` (population) |
| argmax per row | `x.argmax(axis=1)` → `(N,)` |
| running totals | `np.cumsum(x, axis=0)`, `np.maximum.accumulate(x)` |
| quantiles | `np.median(x)`, `np.quantile(x, [0.25, 0.75])`, `np.percentile(x, 95)` |
| ignore NaNs | `np.nansum`, `np.nanmean`, `np.nanmax` |
| counts of integer labels | `np.bincount(y, minlength=K)`, weighted: `np.bincount(y, weights=w, minlength=K)` |
| unique values | `vals, inv, counts = np.unique(x, return_inverse=True, return_counts=True)` |
| group sums by label | `np.bincount(labels, weights=values)` or `np.add.at(out, labels, values)` |
| norms | `np.linalg.norm(x, axis=1)`, `np.sqrt((x ** 2).sum(-1))` |
| all / any / how many | `np.all(x > 0, axis=1)`, `np.any(np.isnan(x))`, `np.count_nonzero(x > 0, axis=0)` |
| weighted mean | `np.average(x, weights=w, axis=0)` |
| running product, range | `np.cumprod(x)`, `np.ptp(x, axis=0)` (max minus min) |
| segment sums of consecutive runs | `np.add.reduceat(x, starts)` (`starts` sorted, one per segment) |
| scatter-max / scatter-min | `np.maximum.at(out, idx, vals)`, `np.minimum.at(out, idx, vals)` (start `out` at `-np.inf` / `np.inf`) |

## Index, gather, scatter

| Want | Code |
|---|---|
| pick `x[i, y[i]]` for every row | `x[np.arange(N), y]` → `(N,)` |
| gather along an axis | `np.take_along_axis(x, idx, axis=1)` (`idx` has the same number of dims as `x`) |
| scatter along an axis | `np.put_along_axis(x, idx, values, axis=1)` (in place) |
| scatter-add with repeated indices | `np.add.at(acc, idx, vals)`; `acc[idx] += vals` adds **once** per repeated index |
| sort / argsort | `np.sort(x, axis=-1)`, `order = np.argsort(x)`, descending: `np.argsort(-x)` |
| sort by several keys | `np.lexsort((secondary, primary))` (the **last** key is the primary one) |
| argmax of a matrix as (row, col) | `np.unravel_index(x.argmax(), x.shape)`; back to flat: `np.ravel_multi_index((r, c), x.shape)` |
| top-k indices, unsorted, O(n) | `np.argpartition(-x, k - 1, axis=-1)[..., :k]` |
| top-k sorted | `idx = np.argsort(-x, axis=-1)[..., :k]`, values: `np.take_along_axis(x, idx, -1)` |
| ranks (0 = smallest) | `x.argsort().argsort()` |
| invert a permutation | `inv = np.empty_like(p); inv[p] = np.arange(len(p))` (or `np.argsort(p)`) |
| condition | `np.where(cond, a, b)`; indices: `np.nonzero(mask)`, `np.argwhere(mask)` → `(K, ndim)` |
| boolean mask | `x[x > 0]` (1-D result, copy), `x[mask] = 0` (in place) |
| membership | `np.isin(x, values)` |
| sorted insertion points | `np.searchsorted(sorted_arr, v, side="left")` (inverse-CDF sampling, binning) |
| sub-grid by row and column lists | `x[np.ix_(rows, cols)]` (`x[rows, cols]` pairs them up instead) |
| clip | `np.clip(x, lo, hi)`, `np.maximum(x, 0)` (ReLU; `np.max` is the reduction) |

Basic slicing (`x[1:5]`, `x[:, 0]`) returns a **view**: writing to it changes `x`. Fancy and boolean indexing return
a **copy**. The full list is in "Views, copies and memory" below.

## Broadcasting tricks

Comparing an `arange` with itself (or with your data) builds most masks and index tables without a loop. The same
moves solve the Tensor Puzzles (see the PyTorch sheet).

| Want | Code | Shape |
|---|---|---|
| identity | `np.arange(n)[:, None] == np.arange(n)` | `(n, n)` bool |
| one-hot | `y[:, None] == np.arange(K)` (or `np.eye(K)[y]` for floats) | `(N, K)` |
| upper triangle, diagonal included | `np.arange(n)[:, None] <= np.arange(n)` | `(n, n)` |
| causal mask, `True` = may attend | `np.arange(T)[None, :] <= np.arange(T)[:, None]` (key <= query) | `(T, T)` |
| padding mask from lengths | `np.arange(T)[None, :] < lengths[:, None]` | `(B, T)` |
| band of width w around the diagonal | `np.abs(np.arange(n)[:, None] - np.arange(n)) <= w` | `(n, n)` |
| counts per value | `(x[:, None] == np.arange(K)).sum(0)` (= `np.bincount(x, minlength=K)`) | `(K,)` |
| all pairs i < j | `i, j = np.triu_indices(n, k=1)`, then `D[i, j]` | `(n(n-1)/2,)` |
| segment id of every element, from lengths | `np.repeat(np.arange(len(lengths)), lengths)` | `(sum(lengths),)` |
| start offset of each segment | `np.concatenate([[0], np.cumsum(lengths)[:-1]])` | `(S,)` |
| position inside its segment | `np.arange(total) - np.repeat(starts, lengths)` | `(total,)` |
| outer operation of two vectors | `np.add.outer(a, b)`, `np.subtract.outer(a, b)`, `a[:, None] < b` | `(N, M)` |

## From loops to vectorised code

| Loop you were about to write | Vectorised |
|---|---|
| `out[i] = f(x[i])` with arithmetic or math functions | apply it to the whole array: `np.exp(x) * w + b` |
| `out[i, j] = f(a[i], b[j])` | `f(a[:, None], b[None, :])` → `(N, M)` |
| `out[i] = x[i, idx[i]]` | `x[np.arange(N), idx]` |
| `if x[i] > t: x[i] = v` | `x[x > t] = v`, or `np.where(x > t, v, x)` for a new array |
| `if keep(x[i]): out.append(x[i])` | `x[keep_mask]` |
| `counts[y[i]] += 1` | `np.bincount(y, minlength=K)` |
| `acc[idx[i]] += v[i]` | `np.add.at(acc, idx, v)` (plain `acc[idx] += v` loses repeated indices) |
| `out[i] = out[i - 1] + x[i]` | `np.cumsum(x)`; running max `np.maximum.accumulate(x)` |
| `out[i] = x[i + 1] - x[i]` | `np.diff(x)` |
| mean of every window of length k | `moving_average` below, or `sliding_window_view(x, k).mean(-1)` |
| sort or top-k inside every row | `np.sort(x, axis=1)`, `np.argpartition(-x, k - 1, axis=1)[:, :k]` |
| mean per group label | `group_mean` below |
| loop over pairs i < j | `np.triu_indices(n, k=1)` |
| triple loop for a matrix product | `A @ B`, or `np.einsum` for anything fancier |
| `y[t] = x[t] + g * y[t - 1]` (a linear recurrence) | keep the O(T) loop; vectorising needs `g ** (t - s)` weights and O(T^2) memory |

```python
def moving_average(x, k):                  # (n,) -> (n - k + 1,): mean of each length-k window, O(n)
    c = np.cumsum(np.concatenate([[0.0], x]))
    return (c[k:] - c[:-k]) / k            # = np.convolve(x, np.ones(k) / k, mode="valid")


def group_mean(values, groups, n_groups):  # values (N,), integer groups (N,) -> (n_groups,); empty groups give 0
    sums = np.bincount(groups, weights=values, minlength=n_groups)
    counts = np.bincount(groups, minlength=n_groups)
    return sums / np.maximum(counts, 1)


def ranks(x):                              # 0 = smallest; ties keep their original order (stable sort)
    r = np.empty(len(x), dtype=np.int64)
    r[np.argsort(x, kind="stable")] = np.arange(len(x))     # scatter positions back: an inverse permutation
    return r


def discounted_returns(rewards, gamma):    # G[t] = r[t] + gamma * G[t + 1]: a recurrence, so loop backwards
    G = np.zeros(len(rewards))
    running = 0.0
    for t in range(len(rewards) - 1, -1, -1):
        running = rewards[t] + gamma * running
        G[t] = running
    return G
```

## Views, copies and memory

| Operation | Result |
|---|---|
| basic slicing `x[1:5]`, `x[:, 0]`, `x[::2]`, `x[None]`, `x.T`, `x.transpose(...)`, `np.swapaxes` | **view**: writes go through to `x` |
| `x.reshape(...)`, `x.ravel()` | view when the strides allow it, otherwise a copy |
| `np.broadcast_to`, `sliding_window_view` | read-only view (several positions share one element) |
| fancy `x[[0, 2]]`, boolean `x[mask]`, `x.flatten()`, `x.astype(t)`, `np.concatenate`, `np.stack`, `x.copy()` | **copy** |
| `x += 1`, `x[...] = 0`, `np.add(a, b, out=a)`, `rng.shuffle(x)` | in place: every view of `x` sees the change |
| `x = x + 1` | a new array; views of the old one keep the old values |

- `np.shares_memory(a, b)` tells you whether two arrays overlap; `x.base is not None` means `x` is a view.
- `x.strides` is the number of **bytes** to step along each axis; a transpose just swaps them, which is why it is
  free. `x.flags["C_CONTIGUOUS"]` and `np.ascontiguousarray(x)` matter before handing arrays to C code.
- A function that modifies an argument in place modifies the caller's array. Start with `x = x.copy()` if you must
  not change the input (tests often check this).
- `out=` arguments (`np.matmul(a, b, out=buf)`) and in-place ops avoid allocating in hot loops.

## einsum and matrix products

| Operation | einsum | Alternative |
|---|---|---|
| matrix product | `"ij,jk->ik"` | `A @ B` |
| batched matrix product | `"bij,bjk->bik"` | `A @ B` (batch dims broadcast) |
| dot product | `"i,i->"` | `a @ b` |
| outer product | `"i,j->ij"` | `a[:, None] * b[None, :]`, `np.outer` |
| row-wise dot products | `"nd,nd->n"` | `(A * B).sum(-1)` |
| all pairwise dot products | `"nd,md->nm"` | `A @ B.T` |
| quadratic form per row `x_n^T M x_n` | `"nd,de,ne->n"` | `((X @ M) * X).sum(-1)` |
| trace / diagonal | `"ii->"` / `"ii->i"` | `np.trace`, `np.diag` |
| transpose | `"ij->ji"` | `A.T` |
| attention scores | `"bhqd,bhkd->bhqk"` | `Q @ K.swapaxes(-1, -2)` |
| attention output | `"bhqk,bhkd->bhqd"` | `P @ V` |

`*` is element-wise; `@` is a matrix product; `np.dot` on N-D arrays has surprising semantics, prefer `@` or
`einsum`. An index that appears in the inputs but not after `->` is summed over.

## Linear algebra

| Want | Code | Note |
|---|---|---|
| solve `A x = b` | `np.linalg.solve(A, b)` | faster and more accurate than `inv(A) @ b` |
| least squares | `np.linalg.lstsq(X, y, rcond=None)[0]` | handles rank deficiency |
| inverse, pseudo-inverse | `np.linalg.inv(A)`, `np.linalg.pinv(A)` | |
| symmetric eigendecomposition | `w, V = np.linalg.eigh(S)` | eigenvalues **ascending**, columns of `V` are eigenvectors |
| general eigendecomposition | `w, V = np.linalg.eig(A)` | may be complex, unordered |
| SVD | `U, s, Vt = np.linalg.svd(X, full_matrices=False)` | `X == U @ np.diag(s) @ Vt == (U * s) @ Vt`; `s` descending |
| Cholesky | `L = np.linalg.cholesky(S)` | lower triangular, `S = L @ L.T`; fails if not positive definite |
| log-determinant | `sign, logdet = np.linalg.slogdet(S)` | or `2 * np.log(np.diag(L)).sum()` from Cholesky |
| QR, rank, norms | `np.linalg.qr(A)`, `np.linalg.matrix_rank(A)`, `np.linalg.norm(A, "fro")` | `norm(A, 2)` is the largest singular value |
| determinant, powers, Kronecker | `np.linalg.det(A)`, `np.linalg.matrix_power(A, k)`, `np.kron(A, B)` | prefer `slogdet` for anything bigger than 3 x 3 |
| batched solve / inverse | `np.linalg.solve(A, b[..., None])[..., 0]` for `A (B, n, n)`, `b (B, n)` | every `np.linalg` routine broadcasts over leading axes |

No triangular solver in NumPy itself: `np.linalg.solve(L, b)` works (it ignores the structure). Add jitter
`S + 1e-6 * np.eye(d)` before a Cholesky of a covariance estimate.

## Numerically stable formulas

```python
def logsumexp(x, axis=-1, keepdims=False):
    m = x.max(axis=axis, keepdims=True)
    out = m + np.log(np.exp(x - m).sum(axis=axis, keepdims=True))
    return out if keepdims else out.squeeze(axis)

def softmax(x, axis=-1):
    z = np.exp(x - x.max(axis=axis, keepdims=True))      # shift so the largest exponent is 0
    return z / z.sum(axis=axis, keepdims=True)

def log_softmax(x, axis=-1):
    return x - logsumexp(x, axis=axis, keepdims=True)    # never np.log(softmax(x)): log(0) = -inf

def sigmoid(x):
    return np.exp(-np.logaddexp(0.0, -x))                 # no overflow warning for large |x|

def cross_entropy(logits, y):                             # logits (N, K), integer labels y (N,)
    return -log_softmax(logits)[np.arange(len(y)), y].mean()

def bce_with_logits(z, y):                                # log(1 + e^-|z|) form
    return (np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z)))).mean()

def pairwise_sq_dists(X, Y):                              # (N, D), (M, D) -> (N, M), memory O(NM)
    d = (X ** 2).sum(1)[:, None] + (Y ** 2).sum(1)[None, :] - 2 * X @ Y.T
    return np.maximum(d, 0.0)                             # round-off can make it slightly negative
```

- `np.log1p(x)` and `np.expm1(x)` for small `x`; `np.logaddexp(a, b)` for `log(e^a + e^b)`.
- Divide by `np.maximum(norm, eps)` and take `np.log(np.clip(p, eps, 1))` when a zero is possible.
- Compare floats with `np.allclose(a, b, rtol=1e-5, atol=1e-8)` or `np.testing.assert_allclose`.
- Sum many small numbers in `float64`; variance via `((x - x.mean()) ** 2).mean()` rather than
  `(x ** 2).mean() - x.mean() ** 2` (catastrophic cancellation).

## Classic ML snippets

| Task | Code |
|---|---|
| one-hot | `np.eye(K)[y]` → `(N, K)` |
| softmax + cross-entropy gradient w.r.t. logits | `(softmax(logits) - np.eye(K)[y]) / N` (np03) |
| accuracy | `(logits.argmax(1) == y).mean()` |
| standardise features | `(X - X.mean(0)) / (X.std(0) + 1e-8)`; reuse the **training** mean and std on test data |
| train / test split | `p = rng.permutation(N); tr, te = p[:n_tr], p[n_tr:]` |
| mini-batches | `for i in range(0, N, B): idx = p[i:i + B]` |
| linear / ridge regression | `w = np.linalg.solve(X.T @ X + lam * np.eye(D), X.T @ y)` (np07) |
| logistic regression gradient | `X.T @ (sigmoid(X @ w) - y) / N` (np08) |
| k-means assignment / update | `labels = pairwise_sq_dists(X, C).argmin(1)`; `C[k] = X[labels == k].mean(0)` (np09) |
| PCA | `Xc = X - X.mean(0); U, s, Vt = svd(Xc, full_matrices=False); Z = Xc @ Vt[:k].T`; explained variance `s**2 / (N - 1)` (np10) |
| k-NN vote | `nn = np.argsort(D, axis=1)[:, :k]; votes = y[nn]; pred = np.array([np.bincount(v).argmax() for v in votes])` |
| covariance | `np.cov(X, rowvar=False)` or `Xc.T @ Xc / (N - 1)` |
| Gaussian log-density | `L = cholesky(S); z = solve(L, (x - mu).T); -0.5 * (z**2).sum(0) - np.log(np.diag(L)).sum() - 0.5 * d * np.log(2 * np.pi)` (np19) |
| KL between Gaussians | `0.5 * (np.trace(inv(S1) @ S0) + dm @ inv(S1) @ dm - d + logdet(S1) - logdet(S0))`, `dm = mu1 - mu0` |
| Gumbel-max sampling | `(logits + rng.gumbel(size=logits.shape)).argmax(-1)` (np18) |
| inverse-CDF categorical sample | `c = np.cumsum(p); np.searchsorted(c, rng.random(n) * c[-1], side="right")` (scaling by `c[-1]` guards against round-off) |
| Box-Muller | `u1 = 1 - rng.random(n)` (in (0, 1], so the log is finite); `r = np.sqrt(-2 * np.log(u1))`; `z0, z1 = r * np.cos(2 * np.pi * u2), r * np.sin(2 * np.pi * u2)` |
| numerical integration | `np.trapezoid(f, x)` (`np.trapz` was deprecated in NumPy 2.0 and is gone in your 2.5) |

```python
def iou_matrix(a, b):                      # boxes (N, 4) and (M, 4) as (x1, y1, x2, y2) -> (N, M)  (np16)
    lt = np.maximum(a[:, None, :2], b[None, :, :2])      # top-left corner of each intersection
    rb = np.minimum(a[:, None, 2:], b[None, :, 2:])      # bottom-right corner
    inter = np.clip(rb - lt, 0, None).prod(-1)           # empty intersections get width or height 0
    area = lambda x: (x[:, 2] - x[:, 0]) * (x[:, 3] - x[:, 1])
    return inter / (area(a)[:, None] + area(b)[None, :] - inter)
```

## Statistics and signals

| Want | Code |
|---|---|
| moving average | `np.convolve(x, np.ones(k) / k, mode="valid")` (`"same"` keeps the length, with edge effects) |
| exponential moving average | a loop: `m = beta * m + (1 - beta) * x[t]`; debias with `m / (1 - beta ** (t + 1))` |
| histogram, bin index | `counts, edges = np.histogram(x, bins=20)`; `idx = np.digitize(x, edges[1:-1])` → `0..19` |
| z-scores | `(x - x.mean(0)) / x.std(0)` |
| correlation | `np.corrcoef(x, y)[0, 1]`; matrix over columns: `np.corrcoef(X, rowvar=False)` |
| empirical CDF at `v` | `np.searchsorted(np.sort(x), v, side="right") / len(x)` |
| linear interpolation | `np.interp(x_new, xp, fp)` (`xp` increasing; clamps outside the range) |
| polynomial fit | `c = np.polyfit(x, y, deg)` (highest power first), `np.polyval(c, x_new)` |
| spectrum of a real signal | `np.fft.rfft(x)`, frequencies `np.fft.rfftfreq(len(x), d=dt)`, power `np.abs(F) ** 2` |
| bootstrap confidence interval | `idx = rng.integers(0, N, (R, N)); stats = f(x[idx], axis=1); np.quantile(stats, [0.025, 0.975])` (un10) |

## Gradient check (np13)

```python
def numerical_grad(f, x, eps=1e-6):         # f: array -> float; use float64 everywhere
    g = np.zeros_like(x, dtype=np.float64)
    for i in np.ndindex(x.shape):
        old = x[i]
        x[i] = old + eps; fp = f(x)
        x[i] = old - eps; fm = f(x)
        x[i] = old                          # restore!
        g[i] = (fp - fm) / (2 * eps)        # central difference: error O(eps^2)
    return g

# relative error: |a - n| / max(|a| + |n|, tiny); below 1e-6 is good, above 1e-3 is a bug
```

## Manual backprop rules (np12, np14)

| Forward | Backward (given `dout` with the shape of `out`) |
|---|---|
| `out = X @ W + b` | `dX = dout @ W.T`, `dW = X.T @ dout`, `db = dout.sum(0)` |
| `out = np.maximum(X, 0)` | `dX = dout * (X > 0)` |
| `out = sigmoid(X)` | `dX = dout * out * (1 - out)` |
| `out = np.tanh(X)` | `dX = dout * (1 - out ** 2)` |
| `out = X.sum(axis=1, keepdims=True)` | `dX = np.broadcast_to(dout, X.shape)` |
| `out = X * Y` (with broadcasting) | `dX = dout * Y`, then **sum over the broadcast axes** to get back `X.shape` |
| `out = softmax(X)` per row | `dX = out * (dout - (dout * out).sum(-1, keepdims=True))` |

Shape rule: a gradient always has the shape of the thing it is the gradient of. If a parameter was broadcast in
the forward pass, sum the gradient over those axes.

## dtype traps

| Trap | Example | Fix |
|---|---|---|
| integer array silently stays integer | `x = np.array([1, 2]); x[0] = 0.7` → `0` | `np.array(..., dtype=float)` |
| in-place op cannot cast | `int_arr += 0.5` raises `UFuncTypeError` | `x = x + 0.5` or convert first |
| small ints overflow silently | `np.array([200], np.uint8) + 100` → `44` | widen with `.astype(np.int64)` |
| `float32` accumulates error | big sums, gradient checks | `float64` for checks and statistics |
| `==` is element-wise | `if a == b:` raises "truth value is ambiguous" | `np.array_equal(a, b)`, `np.allclose` |
| shape `(N,)` vs `(N, 1)` | `y - y_hat[:, None]` → `(N, N)` | `assert y.shape == y_hat.shape` |
| `np.max` vs `np.maximum` | `np.max(x, 0)` is a reduction over axis 0 | `np.maximum(x, 0)` for ReLU |
| `rng.integers(0, k)` | excludes `k`, like `range` | `endpoint=True` to include it |
| `np.empty` | contains garbage | `np.zeros` unless you fill every entry |

## Debug helpers

```python
print(x.shape, x.dtype, x.min(), x.max())
assert np.isfinite(x).all(), "NaN or inf"
np.set_printoptions(precision=3, suppress=True)   # readable prints
np.seterr(over="raise", divide="raise", invalid="raise")   # find the first overflow / 0-division / NaN
np.testing.assert_allclose(mine, ref, rtol=1e-6, atol=1e-8)
```
