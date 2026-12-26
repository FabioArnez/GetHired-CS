"""pt18 · Tensor Puzzles II: Masks, Scatter and Buckets  (hard · 40 min)

Skills: one-hot tables as gather / scatter-add, padding masks, cumsum tricks, flat indices, where
Similar: Tensor Puzzles 12 to 21 (srush/Tensor-Puzzles)
Why it matters: masks, scatter-adds and bucketing are the loop-free forms of "if", "add each
item into its group" and "which bin is this in?". They run through ML code: padding masks for
variable-length sequences, token or action histograms, segment sums in graph networks and
object-centric world models, discretizing continuous actions, depths or returns into bins.
Building them from nothing but tables and matmuls makes you see the one-hot matrix hidden inside
each library call, which is exactly what "how would you do this without a loop?" probes.

Problem
-------
Ten more one-line puzzles, under the same rules as pt17 (a test checks them):

  * The body of each puzzle is a single `return` statement on one line, and the expression
    after `return` is shorter than 80 characters.
  * Allowed: the given helpers (below); indexing and slicing, including `None` for a new axis
    and integer tensors as indices (`a[idx]`); broadcasting; arithmetic (+ - * / // % **) and
    comparison operators, and `&` on boolean tensors; matrix multiply `@`; `.shape`; Python's
    builtin `max` on plain ints; and any puzzle defined ABOVE the one you are solving.
  * Not allowed: any other function or method call (no `.sum()`, `.view()`, `.reshape()`,
    `torch.anything`, `len`), any attribute other than `.shape`, loops, comprehensions,
    lambdas, and `x if c else y` (use `where`).
  * Integer (int64) tensors in and out, as in the original puzzles, except linspace and
    heaviside, which work on float tensors. Sizes are ints >= 1.

Given helpers: `arange` and `where` as in pt17, plus pt17's answers to ones, outer, eye, triu
and cumsum, written out as one-liners. They are spoilers for pt17, so solve pt17 first.

The puzzles (`tensor` below is torch.tensor):

  12. compress(g, v, i) -> (i,): g is an (i,) bool mask and v an (i,) tensor. Keep the v[k] whose
      g[k] is True, in their original order, packed to the front; fill the remaining slots with 0.
          compress(tensor([True, False, True, True]), tensor([5, 6, 7, 8]), 4)  ->  [5, 7, 8, 0]
  13. pad_to(a, i, j) -> (j,): a has length i. Cut it to its first j entries if j < i, otherwise
      append zeros until it has length j.
          pad_to(tensor([1, 2, 3]), 3, 5)  ->  [1, 2, 3, 0, 0]
          pad_to(tensor([1, 2, 3]), 3, 2)  ->  [1, 2]
  14. sequence_mask(values, length) -> (i, j): values is (i, j) and length is (i,) with entries in
      [0, j]. out[r, c] = values[r, c] when c < length[r], else 0 (zero the padding of each row).
          sequence_mask(tensor([[1, 2, 3], [4, 5, 6]]), tensor([1, 3]))  ->  [[1, 0, 0], [4, 5, 6]]
  15. bincount(a, j) -> (j,): a is (i,) with entries in [0, j); out[x] = how many times x occurs.
          bincount(tensor([0, 2, 2, 3]), 5)  ->  [1, 0, 2, 1, 0]
  16. scatter_add(values, link, j) -> (j,): values and link are (i,), link has entries in [0, j).
      Start from zeros and add values[k] into slot link[k] for every k (repeated slots accumulate).
          scatter_add(tensor([5, 1, 7, 2]), tensor([0, 2, 0, 1]), 3)  ->  [12, 2, 1]
  17. flatten(a, i, j) -> (i * j,): the (i, j) tensor a read row by row, out[r * j + c] = a[r, c].
          flatten(tensor([[1, 2, 3], [4, 5, 6]]), 2, 3)  ->  [1, 2, 3, 4, 5, 6]
  18. linspace(i, j, n) -> (n,) float: i and j are (1,) float tensors. n evenly spaced values that
      start at i and end at j (both included); n = 1 gives [i].
          linspace(tensor([0.0]), tensor([1.0]), 5)  ->  [0.0, 0.25, 0.5, 0.75, 1.0]
  19. heaviside(a, b) -> (i,) float: a and b are (i,) float tensors. out[k] = 1 where a[k] > 0,
      0 where a[k] < 0, and b[k] where a[k] == 0 (the step function, as torch.heaviside).
          heaviside(tensor([-2.0, 0.0, 3.0]), tensor([0.5, 0.5, 0.5]))  ->  [0.0, 0.5, 1.0]
  20. repeat(a, d) -> (d[0], i): a is (i,) and d is a (1,) int tensor; d[0] rows, each equal to a.
          repeat(tensor([1, 2, 3]), tensor([2]))  ->  [[1, 2, 3], [1, 2, 3]]
  21. bucketize(v, boundaries) -> (i,): v is (i,), boundaries is (m,) sorted ascending.
      out[k] = how many boundaries are <= v[k], i.e. torch.bucketize(v, boundaries, right=True).
          bucketize(tensor([0, 3, 5, 9]), tensor([1, 3, 5, 7]))  ->  [0, 2, 3, 4]

Aim for
-------
Most of these are "build the right 0/1 table, then @". `eye(j)[a]` is the (i, j) one-hot matrix
of a, and `x @ eye(j)[a]` adds every x[k] into slot a[k]. For each answer, be able to say the
shape of every piece and, in one sentence, what out[k] equals.
"""

from __future__ import annotations

import torch


def arange(i: int) -> torch.Tensor:
    return torch.arange(i)


def where(q: torch.Tensor, a: torch.Tensor | int | float, b: torch.Tensor | int | float) -> torch.Tensor:
    return torch.where(q, a, b)


def ones(i: int) -> torch.Tensor:  # pt17
    return arange(i) * 0 + 1


def outer(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:  # pt17
    return a[:, None] * b[None, :]


def eye(j: int) -> torch.Tensor:  # pt17
    return where(arange(j)[:, None] == arange(j), 1, 0)


def triu(j: int) -> torch.Tensor:  # pt17
    return where(arange(j)[:, None] <= arange(j), 1, 0)


def cumsum(a: torch.Tensor) -> torch.Tensor:  # pt17
    return a @ triu(a.shape[0])


# >>> HIDE
HINTS = [
    "One-hot tables do the heavy lifting. eye(j)[a] is (i, j) with a single 1 per row, at column a[k]. "
    "Then x @ eye(j)[a] adds x[k] into slot a[k] (scatter_add), and with x = ones(i) it counts "
    "(bincount). pad_to is a @ T with T[r, c] = [r == c] of shape (i, j).",
    "compress: a kept v[k] goes to slot cumsum(g * 1)[k] - 1 (g * 1 turns the bools into ints). Build the "
    "(i, i) table 'g[k] is True AND that slot equals column c' with & and ==; then v @ where(table, 1, 0).",
    "sequence_mask: where(arange(j) < length[:, None], values, 0), with j = values.shape[1]. flatten: output "
    "position p comes from row p // j and column p % j, so index a with two integer tensors. repeat: an "
    "outer product with ones(d[0]). bucketize: the (i, m) table v[:, None] >= boundaries, times ones(m).",
    "linspace: i + (j - i) * arange(n) / max(n - 1, 1) (max keeps n = 1 from dividing by zero). "
    "heaviside: nest two wheres, the outer one for a == 0 (returning b), the inner one for a > 0.",
]
# <<< HIDE


def compress(g: torch.Tensor, v: torch.Tensor, i: int) -> torch.Tensor:
    # >>> SOLUTION
    # table[k, c] = 1 if v[k] is kept and its slot cumsum(g)[k] - 1 is c; then v @ table moves it there
    return v @ where(g[:, None] & (cumsum(g * 1)[:, None] == arange(i) + 1), 1, 0)
    # <<< SOLUTION


def pad_to(a: torch.Tensor, i: int, j: int) -> torch.Tensor:
    # >>> SOLUTION
    # (i,) @ (i, j) "identity, cut or extended with zero columns" -> (j,)
    return a @ where(arange(i)[:, None] == arange(j), 1, 0)
    # <<< SOLUTION


def sequence_mask(values: torch.Tensor, length: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (j,) < (i, 1) broadcasts to the (i, j) table "column c is inside row r's length"
    return where(arange(values.shape[1]) < length[:, None], values, 0)
    # <<< SOLUTION


def bincount(a: torch.Tensor, j: int) -> torch.Tensor:
    # >>> SOLUTION
    # eye(j)[a] is the (i, j) one-hot matrix of a; summing its rows counts each value
    return ones(a.shape[0]) @ eye(j)[a]
    # <<< SOLUTION


def scatter_add(values: torch.Tensor, link: torch.Tensor, j: int) -> torch.Tensor:
    # >>> SOLUTION
    # out[c] = sum_k values[k] * [link[k] == c]
    return values @ eye(j)[link]
    # <<< SOLUTION


def flatten(a: torch.Tensor, i: int, j: int) -> torch.Tensor:
    # >>> SOLUTION
    # flat position p = r * j + c  <=>  r = p // j, c = p % j (paired integer indices)
    return a[arange(i * j) // j, arange(i * j) % j]
    # <<< SOLUTION


def linspace(i: torch.Tensor, j: torch.Tensor, n: int) -> torch.Tensor:
    # >>> SOLUTION
    # / is true division, so the int64 arange becomes float; max avoids 0 / 0 when n = 1
    return i + (j - i) * arange(n) / max(n - 1, 1)
    # <<< SOLUTION


def heaviside(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # the inner where is int64; the outer where promotes to b's float dtype
    return where(a == 0, b, where(a > 0, 1, 0))
    # <<< SOLUTION


def repeat(a: torch.Tensor, d: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (d[0], 1) * (1, i): every row is a
    return outer(ones(d[0]), a)
    # <<< SOLUTION


def bucketize(v: torch.Tensor, boundaries: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (i, m) table "boundary b <= v[k]", summed over the boundaries by @ ones(m)
    return where(v[:, None] >= boundaries, 1, 0) @ ones(boundaries.shape[0])
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The general moves (the same four as pt17, used harder):
#     1. Index-relation tables: arange(n)[:, None] OP arange(m), or a data-dependent version such
#        as arange(j) < length[:, None] (sequence_mask) or v[:, None] >= boundaries (bucketize).
#     2. x @ one_hot_table as a scatter-add or a gather. With T = eye(j)[link] (one 1 per row),
#        values @ T adds values[k] into column link[k] (scatter_add; bincount is the same with
#        values = ones). Transposed, T @ y picks y[link[k]] for every k (a gather). compress and
#        pad_to are the same move with a table that encodes "where does element k go?".
#     3. Integer index tensors reorder, repeat or select: flatten turns each flat position into
#        (row, column) with // and %; a[arange(n) * 0] would repeat a[0] n times.
#     4. where instead of if: heaviside is a two-level if/else; sequence_mask is "keep or zero".
# * compress, out loud: "cumsum(g * 1)[k] counts the kept entries up to and including k, so a kept
#   v[k] belongs in slot cumsum[k] - 1. The (i, i) table is 1 at (k, c) exactly when g[k] is True
#   and c + 1 == cumsum[k]. Each column has at most one 1, so v @ table puts v[k] into slot c and
#   leaves 0 where nothing lands." That is stable stream compaction, and "a prefix sum gives every
#   survivor its output address" is the standard parallel algorithm behind boolean masking.
# * Cost: compress, pad_to, bincount, scatter_add and bucketize all materialize an O(n * j) table
#   (n inputs times j slots or boundaries), and the @ does O(n * j) work, where the real
#   operations need O(n) (plus O(n log m) for bucketize's binary search). With a 50k-token
#   vocabulary and a 4k-token batch, the one-hot table for bincount is 2 * 10^8 int64 entries,
#   1.6 GB, to compute a 50k-entry histogram. Real code uses torch.bincount / scatter_add_ /
#   index_add_ (pt03), v[mask] for compress, F.pad or a[:j] for pad_to, x.reshape(-1),
#   torch.linspace, torch.bucketize (binary search). The one-hot form is still the right mental
#   model, and it is a fair choice when j is small (a few classes or segments): one dense matmul
#   can beat scattered atomic adds on an accelerator, and a soft one-hot (see below) makes the
#   assignment itself differentiable.
# * Pitfalls: compress without the `g[:, None] &` term sends every dropped element to the slot of
#   the previous kept one; bincount via eye(j)[a] needs every a[k] in [0, j) (out of range raises
#   an index error, a negative value silently wraps to the last bins); linspace with n = 1 divides
#   by zero without the max; heaviside with a single where(a > 0, 1, 0) (or a >= 0) gets the
#   a == 0 slots wrong, they must come from b through a second where; sequence_mask needs length
#   as a COLUMN (length[:, None]), otherwise it broadcasts along the wrong axis or fails.
# * Follow-ups: "bucketize with right=False?" -> count boundaries strictly below v: use >.
#   "Batched sequence_mask for attention?" -> keep = arange(T)[None, :] < lengths[:, None], then
#   keep[:, None, None, :] for (B, H, Tq, Tk) scores. "Differentiable histogram?" -> replace the
#   hard one-hot with a soft assignment (softmax over negative distances to bin centers).
#   "Inverse of flatten?" -> unflatten: out[r, c] = a[r * j + c], index with outer-style tables.
# * Related: pt17 (part I, do it first), pt03 (bincount via scatter_add_, segment_mean via
#   index_add_), np04 (indexing drills), np05 (einsum: a one-hot table times values is
#   einsum("k,kc->c", values, T)), pt08 (padding masks in a collate function).
# <<< HIDE
