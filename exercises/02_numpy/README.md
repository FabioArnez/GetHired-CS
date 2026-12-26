# NumPy for interviews

ML coding rounds often say "no PyTorch, just NumPy". What they test is whether you can turn
a formula into array code without loops, and do it without shape bugs. You should be able to
say the shape of every intermediate array out loud, and know when NumPy copies data and when
it silently shares it.

This page covers the rules you need for the 22 exercises below. Work through them in order the
first time: np01 to np06 are drills, np07 to np11 are classic algorithms, np12 to np22 are the
ML building blocks (backprop, conv, attention, sampling, Gaussians).

```bash
python gym.py list numpy       # status of every exercise in this track
python gym.py start np01       # read the problem, start the clock
python gym.py test np01        # run the tests on your attempt
python gym.py hint np01        # one hint at a time
```

---

## 1. Broadcasting

Two shapes are compatible when, **aligned from the right**, each pair of dimensions is either
equal or one of them is 1. Missing leading dimensions count as 1. Size-1 dimensions are
stretched (virtually, without copying) to match.

| a.shape | b.shape | result | why |
|---|---|---|---|
| `(5, 4)` | `(4,)` | `(5, 4)` | `(4,)` is read as `(1, 4)` |
| `(5, 4)` | `(5,)` | **error** | aligned from the right: 4 vs 5. Use `b[:, None]` → `(5, 1)` |
| `(3, 1)` | `(1, 4)` | `(3, 4)` | outer-product pattern: all pairs |
| `(n, 1, d)` | `(1, m, d)` | `(n, m, d)` | all pairwise differences (costs n·m·d memory) |
| `(B, T, D)` | `(D,)` | `(B, T, D)` | a bias or LayerNorm scale |
| `(B, H, T, S)` | `(B, 1, 1, S)` | `(B, H, T, S)` | a padding mask shared by all heads and queries |
| `(N,)` | `(N, 1)` | `(N, N)` | **the silent bug**: `y_pred - y[:, None]` gives an N×N matrix, not residuals |

Tools: `x[:, None]` (same as `x[:, np.newaxis]`) inserts a size-1 axis; `keepdims=True` keeps
the reduced axis as size 1 so that the result broadcasts back against the input.

Habit: when a result has an unexpected size, print `.shape` of every operand before you
change any code. Add `assert out.shape == (N, C)` lines in your solutions.

## 2. `axis` and `keepdims`

`axis=k` is the axis that **disappears**. For `X` of shape `(N, D)`:

* `X.sum(axis=0)` → `(D,)`: sums over the N rows (one value per column / feature).
* `X.sum(axis=1)` → `(N,)`: one value per row / example.
* `X.sum(axis=1, keepdims=True)` → `(N, 1)`: so `X / X.sum(axis=1, keepdims=True)` normalises rows.
* `axis=-1` is the last axis: the safe default for "per feature vector" operations on any batch shape.
* `axis=(1, 2)` reduces several axes at once (e.g. per-channel statistics over height and width).

## 3. Views vs copies

A **view** shares memory with the original: writing to it changes the original.

| operation | result |
|---|---|
| basic slicing `x[1:, ::2]`, `x[0]`, `x[..., 0]` | view |
| `x.T`, `x.swapaxes`, `x[:, None]`, `np.broadcast_to` | view |
| `x.reshape(...)`, `x.ravel()` | view when the memory layout allows it, otherwise a copy |
| `x.flatten()`, `x.copy()`, `np.array(x)` | copy |
| fancy indexing `x[[0, 2]]`, boolean indexing `x[mask]` | copy |
| arithmetic `x + 1`, `np.where(...)` | new array |
| `sliding_window_view`, `as_strided` | view (read-only / dangerous) |

How to tell: **`np.shares_memory(a, b)`**. (`a.base is b` is unreliable: if `b` is itself a view,
`a.base` points to the original owner.)

Consequences you will meet in the exercises:

* `x[mask] = 0` and `x[idx] = v` **do** modify `x` (assignment through indexing writes in place).
* `x[idx][0] = 5` does **not** modify `x` (`x[idx]` is a copy; you wrote into the copy).
* `y = x` is not a copy at all (same object). A function that must not modify its input
  should use `np.where`, arithmetic, or an explicit `.copy()`.
* `a += 1` writes in place (other views see it); `a = a + 1` creates a new array.
* `x.T.reshape(-1)` must copy, because the transposed data are not contiguous in memory. In
  PyTorch the same situation is the `.view()` error after a `transpose` (use `.reshape`).

## 4. Basic vs advanced (fancy) indexing

* **Basic**: integers and slices. Result is a view, dimensions indexed by an integer disappear.
* **Advanced**: integer arrays or boolean arrays. Result is a copy.
* Several integer arrays are **paired element-wise** (after broadcasting together):
  `X[np.arange(N), y]` → `(N,)` picks `X[i, y[i]]` for each i. This is "the logit of the true class".
* A slice mixed with an array is **not** paired: `X[:, y]` → `(N, len(y))`, every row indexed by
  every label. A classic wrong answer that has plausible-looking numbers.
* `np.take_along_axis(X, idx, axis=1)` is the general gather: `idx` has the same ndim as `X`,
  `out[i, j] = X[i, idx[i, j]]` (`torch.gather`). `np.put_along_axis` is the scatter.
* Gotcha: when advanced indices are separated by a slice, their dimension moves to the front:
  `x.shape == (2, 3, 4)` → `x[0, :, [0, 1]].shape == (2, 3)`, not `(3, 2)`.
* Repeated indices in assignment are **buffered**: `counts[labels] += 1` counts each label at
  most once. Use `np.add.at(counts, labels, 1)` or `np.bincount(labels, minlength=C)`.

## 5. Boolean masks

* `mask = X > 0` has the shape of `X`. `X[mask]` is a **1-D** array of the selected values
  (row-major order); `X[mask.any(axis=1)]` selects whole rows.
* Combine with `&`, `|`, `~` and parentheses: `(X > 0) & (X < 1)`. Python `and` / `or` raise
  "truth value of an array is ambiguous".
* `np.where(cond, a, b)` builds a new array; **both `a` and `b` are computed everywhere**, so
  `np.where(x > 0, np.log(x), 0)` still warns on non-positive `x`. Compute safely first, e.g.
  `np.log(np.where(x > 0, x, 1))`, or use `out=`/`where=` arguments of ufuncs.
* `mask.sum()` counts, `mask.mean()` is a fraction (accuracy = `(pred == y).mean()`).
* NaN: `x == np.nan` is always False; use `np.isnan(x)`.

## 6. dtype pitfalls

* **int vs float**: `a = np.array([1, 2, 3]); a[0] = 0.7` stores `0` (silent truncation). Arrays
  built from Python ints are integer arrays: cast with `.astype(np.float64)` before in-place
  float updates. `/` always returns floats; `//` is floor division.
* **Integer overflow is silent in arrays**: `np.full(3, 2**30, dtype=np.int32) * 4` →
  `[0, 0, 0]`, and `np.arange(3, dtype=np.uint8) - 1` → `[255, 0, 1]`. Images as `uint8` are the
  usual victim: convert to float before subtracting means.
* **float32 vs float64**: float32 has ~7 significant digits (`np.float32(1e8) + 1 == 1e8`).
  Deep-learning code runs in float32 (or lower); tests and finite-difference checks need
  float64 (a central difference with `h = 1e-5` in float32 is noise). NumPy defaults to float64,
  PyTorch to float32: know which one you are in.
* **Promotion (NumPy 2)**: Python scalars adapt to the array (`float32_array * 2.0` stays
  float32), NumPy scalars do not (`float32_array * np.float64(2)` becomes float64). An int64
  array combined with a float32 array gives float64.
* **Overflow / underflow of exp**: `np.exp(710)` is `inf`. Stabilise with the max trick (np02) and
  compute losses from logits (np03, np08).
* `np.float16` tops out at 65504; `bfloat16` is not a NumPy dtype.

## 7. Vectorisation checklist: how to remove a Python loop

1. **Write the loop version first.** It is your correctness reference and your test.
2. **Name the output shape.** Every loop index that survives becomes an axis of the result.
3. **Give each loop index its own axis** with `None` and let broadcasting do the double loop:
   `A[:, None, :] - B[None, :, :]` → `(n, m, d)`.
4. **Sums over an index** become `.sum(axis=...)`, a matmul, or an `einsum` (often avoiding the
   big broadcast intermediate: `||a - b||^2 = ||a||^2 + ||b||^2 - 2 a·b`).
5. **Per-row selection** becomes fancy indexing or `take_along_axis`.
6. **`if` inside the loop** becomes a mask, `np.where`, `np.clip`, `np.maximum`.
7. **Accumulating into buckets** (histograms, per-cluster sums, scatter-add) becomes
   `np.bincount` or `np.add.at`.
8. **Running quantities** (prefix sums, running max) become `cumsum`, `cumprod`,
   `np.maximum.accumulate`.
9. **Check memory**: an `(n, m, d)` intermediate can be gigabytes; chunk over one axis if needed.
10. **Compare against the loop** on small random inputs with `np.testing.assert_allclose`.

Some loops are sequential by nature (gradient-descent steps, EM iterations, recurrences such
as an exponential moving average): keep that outer loop and vectorise its body.

## 8. Must-know functions

| function | what it does | seen in |
|---|---|---|
| `np.einsum('bik,bkj->bij', A, B)` | any contraction / batched product in one line; missing output index = summed | np05, np20 |
| `np.take_along_axis(X, idx, axis)` | gather `X[i, idx[i, j]]` (torch.gather) | np04 |
| `np.argpartition(x, k - 1, axis)` | indices of the k smallest in O(n), unordered; sort only those k | np04, np11 |
| `np.argsort(x, kind='stable')` | sorting indices; argsort of argsort = ranks | np04, np16 |
| `np.bincount(labels, weights, minlength)` | counts / weighted sums per integer label (1-D) | np09, np11 |
| `np.searchsorted(sorted_arr, v)` | insertion positions by binary search: inverse-CDF sampling, histogram bins | np18 |
| `np.cumsum(x, axis)` | prefix sums: moving averages in O(n), CDFs | np06, np18 |
| `np.add.at(a, idx, v)` | unbuffered scatter-add: repeated indices accumulate | np09, np11, np15 |
| `sliding_window_view(x, w, axis)` | all windows as a view, no copy (im2col, framing) | np06, np15 |
| `np.linalg.svd(X, full_matrices=False)` | thin SVD: PCA, effective rank, low-rank approximation | np10 |
| `np.linalg.solve(A, b)` | solve `A x = b`; never `inv(A) @ b` | np07 |
| `np.linalg.lstsq(A, b, rcond=None)` | least squares, works when `A` is rank-deficient | np07 |
| `np.linalg.cholesky(S)` | `S = L L^T` for SPD `S`: Gaussian log-densities, sampling, stable solves | np19, np20 |
| `np.logaddexp`, max-trick logsumexp | log-space sums without overflow | np02, np08, np20 |
| `rng = np.random.default_rng(seed)` | the modern RNG: `rng.normal`, `rng.choice(n, p=...)`, `rng.integers` | np09, np18, np20 |

(`sliding_window_view` lives in `np.lib.stride_tricks`.)

## 9. The exercises

| id | title | what it drills |
|---|---|---|
| np01 | Pairwise Distances Without Loops | broadcasting, the `a² + b² − 2ab` trick, clipping |
| np02 | Stable Softmax, Log-Softmax and LogSumExp | `keepdims`, the max trick |
| np03 | One-Hot, Cross-Entropy and Its Gradient | fancy indexing, stable loss, `softmax − onehot` |
| np04 | Indexing Drills: Gather, Top-k, Ranks | `take_along_axis`, `argpartition`, ranks, masks |
| np05 | Einsum Drills | subscripts, batch indices, ellipsis |
| np06 | Sliding Windows and 1-D Convolution | cumsum, strided views, conv vs cross-correlation |
| np07 | Linear Regression: Closed Form, Ridge, Gradient Descent | `lstsq` / `solve`, unpenalised bias, GD |
| np08 | Logistic Regression from Scratch | stable sigmoid, loss from logits, gradient check |
| np09 | k-Means with k-means++ Initialisation | vectorised assignment, `np.add.at`, D² sampling |
| np10 | PCA via SVD and Whitening | SVD, explained variance, whitening, effective rank |
| np11 | k-Nearest-Neighbours Classifier | distances, top-k, vectorised vote with ties |
| np12 | Two-Layer MLP with Manual Backprop | chain rule on matrices, shapes of gradients |
| np13 | Gradient Checking with Finite Differences | central differences, relative error, float64 |
| np14 | Batch Norm Forward and Backward | per-feature statistics, a non-trivial backward pass |
| np15 | Conv2d via im2col, and Max Pooling | windows as a matrix, conv as one matmul |
| np16 | IoU Matrix and Non-Maximum Suppression | broadcasting boxes, greedy suppression |
| np17 | Attention in NumPy | scaled dot product, masking, stable softmax |
| np18 | Sampling: Inverse CDF, Categorical, Gumbel-Max, Box–Muller | turning uniforms into distributions |
| np19 | Gaussians: Log-Density via Cholesky and KL Divergence | triangular solves, log-determinants |
| np20 | Gaussian Mixture Model with EM | responsibilities in log space, M-step updates |
| np21 | Monte Carlo and Importance Sampling | estimators, variance, self-normalised weights |
| np22 | The Epps–Pulley Normality Statistic | characteristic functions, a test statistic in closed form |
| np23 | Matrix Inversion with Gauss–Jordan and Partial Pivoting | pivoting, LU, why you solve instead of invert |
| np24 | KL Divergence Between Continuous Densities, Numerically | quadrature in log space, Monte Carlo with standard errors |

Suggested order for a first pass: np02 → np01 → np03 → np04 → np05 → np06, then the rest in
order. For a refresher before an interview, redo np01, np03, np09, np12 and np17 against the clock.
