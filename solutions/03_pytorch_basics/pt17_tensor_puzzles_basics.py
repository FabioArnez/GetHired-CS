"""pt17 · Tensor Puzzles I: Broadcasting Building Blocks  (medium · 30 min)

Skills: broadcasting, index-relation tables, integer-tensor indexing, where, matmul as a masked sum
Similar: Tensor Puzzles 1 to 11 (srush/Tensor-Puzzles)
Why it matters: every "vectorise this loop" question, and most silent shape bugs in research
code, come down to fluency with broadcasting and indexing: seeing that a double loop over
(row, column) is a table `arange(n)[:, None] OP arange(m)`, that a gather is an integer index,
and that a masked sum is a matmul with a 0/1 table. These puzzles take the library away so that
only those moves are left. Afterwards, dense one-liners in attention masks, positional encodings
and loss code become much quicker to write, read and explain.

Problem
-------
Rebuild eleven small tensor functions, each in ONE line, under these rules (a test checks them):

  * The body of each puzzle is a single `return` statement on one line, and the expression
    after `return` is shorter than 80 characters.
  * Allowed: the two given helpers `arange(i)` (= torch.arange) and `where(q, a, b)`
    (= torch.where); indexing and slicing, including `None` for a new axis and integer tensors
    as indices (`a[idx]`); broadcasting; arithmetic (+ - * / // % **) and comparison
    operators, and `&` on boolean tensors; matrix multiply `@`; `.shape`; Python's builtin `max`
    on plain ints; and any puzzle defined ABOVE the one you are solving.
  * Not allowed: any other function or method call (no `.sum()`, `.view()`, `.reshape()`,
    `torch.anything`, `len`), any attribute other than `.shape` (so no `.T`), loops,
    comprehensions, lambdas, and `x if c else y` (use `where`).
  * Integers in, integers out: tensor inputs and outputs are int64, as in the original puzzles
    (`arange` and `where(q, 1, 0)` both produce int64). Sizes i, j are ints >= 1, and when a
    puzzle takes `i` it is the length of `a`.

The puzzles (`tensor` below is torch.tensor):

   1. ones(i) -> (i,): every entry is 1.
          ones(3)  ->  [1, 1, 1]
   2. sum_(a) -> (1,): the sum of the entries of an (i,) tensor, kept as a length-1 tensor.
      It is called `sum` in the original; renamed so that it does not hide Python's `sum`.
          sum_(tensor([1, 2, 3]))  ->  [6]
   3. outer(a, b) -> (i, j): out[r, c] = a[r] * b[c] for a of shape (i,) and b of shape (j,).
          outer(tensor([1, 2]), tensor([3, 4, 5]))  ->  [[3, 4, 5], [6, 8, 10]]
   4. diag(a) -> (i,): the main diagonal of a square (i, i) tensor, out[k] = a[k, k].
          diag(tensor([[1, 2], [3, 4]]))  ->  [1, 4]
   5. eye(j) -> (j, j): the identity matrix, 1 on the diagonal and 0 elsewhere.
          eye(3)  ->  [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
   6. triu(j) -> (j, j): out[r, c] = 1 when r <= c (on and above the diagonal), else 0.
          triu(3)  ->  [[1, 1, 1], [0, 1, 1], [0, 0, 1]]
   7. cumsum(a) -> (i,): the running total, out[k] = a[0] + a[1] + ... + a[k].
          cumsum(tensor([1, 2, 3, 4]))  ->  [1, 3, 6, 10]
   8. diff(a, i) -> (i,): out[0] = a[0] and out[k] = a[k] - a[k - 1] for k >= 1.
          diff(tensor([1, 4, 9, 16]), 4)  ->  [1, 3, 5, 7]
   9. vstack(a, b) -> (2, i): two (i,) tensors stacked as rows, a on top.
          vstack(tensor([1, 2, 3]), tensor([4, 5, 6]))  ->  [[1, 2, 3], [4, 5, 6]]
  10. roll(a, i) -> (i,): shift left by one place with wrap-around, out[k] = a[(k + 1) % i]
      (the same as torch.roll(a, -1)).
          roll(tensor([1, 2, 3, 4]), 4)  ->  [2, 3, 4, 1]
  11. flip(a, i) -> (i,): a in reverse order, out[k] = a[i - 1 - k].
          flip(tensor([1, 2, 3]), 3)  ->  [3, 2, 1]

Aim for
-------
The idea that unlocks most of them: `arange(n)[:, None] OP arange(m)` broadcasts to an (n, m)
table whose entry (r, c) answers "r OP c?". `where(table, 1, 0)` turns it into numbers, and `@`
with such a table sums exactly the entries it selects. Say the shape of every piece out loud,
then what one output entry equals.
"""

from __future__ import annotations

import torch


def arange(i: int) -> torch.Tensor:
    return torch.arange(i)


def where(q: torch.Tensor, a: torch.Tensor | int | float, b: torch.Tensor | int | float) -> torch.Tensor:
    return torch.where(q, a, b)


# >>> HIDE
HINTS = [
    "Start from arange: `arange(n) * 0 + 1` is all ones, and `a[arange(n)]` re-indexes a. Add an axis "
    "with [:, None] and broadcasting builds 2-D tables: `arange(n)[:, None] == arange(m)` is True where "
    "row == column (eye); `<=` gives triu.",
    "Matmul with a 0/1 table is a selective sum. `ones(n) @ a[:, None]` adds up all of a (and has shape "
    "(1,)); `a @ triu(n)` puts a[r] into every column c >= r, which is the running total. outer is "
    "`a[:, None] * b[None, :]`.",
    "Reorder with an integer index tensor: roll is `a[(arange(i) + 1) % i]`, flip is `a[i - 1 - arange(i)]`, "
    "diag indexes rows and columns with the SAME arange. diff: `a[arange(i) - 1]` is a shifted right "
    "(slot 0 wraps to a[-1]), so subtract `where(arange(i) > 0, a[arange(i) - 1], 0)`. vstack: "
    "`where(arange(2)[:, None] == 0, a, b)` broadcasts a and b to two rows.",
]
# <<< HIDE


def ones(i: int) -> torch.Tensor:
    # >>> SOLUTION
    return arange(i) * 0 + 1
    # <<< SOLUTION


def sum_(a: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (i,) @ (i, 1) -> (1,): a dot product with ones
    return ones(a.shape[0]) @ a[:, None]
    # <<< SOLUTION


def outer(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (i, 1) * (1, j) broadcasts to (i, j)
    return a[:, None] * b[None, :]
    # <<< SOLUTION


def diag(a: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # paired integer indices pick (0, 0), (1, 1), ...; a[idx[:, None], idx] would give the whole matrix
    return a[arange(a.shape[0]), arange(a.shape[0])]
    # <<< SOLUTION


def eye(j: int) -> torch.Tensor:
    # >>> SOLUTION
    # (j, 1) == (j,) broadcasts to the (j, j) table "row == column"
    return where(arange(j)[:, None] == arange(j), 1, 0)
    # <<< SOLUTION


def triu(j: int) -> torch.Tensor:
    # >>> SOLUTION
    return where(arange(j)[:, None] <= arange(j), 1, 0)
    # <<< SOLUTION


def cumsum(a: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # out[c] = sum_r a[r] * [r <= c] = a[0] + ... + a[c]
    return a @ triu(a.shape[0])
    # <<< SOLUTION


def diff(a: torch.Tensor, i: int) -> torch.Tensor:
    # >>> SOLUTION
    # a[arange(i) - 1] is a shifted right by one; slot 0 would wrap to a[-1], so zero it with where
    return a - where(arange(i) > 0, a[arange(i) - 1], 0)
    # <<< SOLUTION


def vstack(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # the condition is (2, 1); a and b broadcast against it to (2, i): row 0 from a, row 1 from b
    return where(arange(2)[:, None] == 0, a, b)
    # <<< SOLUTION


def roll(a: torch.Tensor, i: int) -> torch.Tensor:
    # >>> SOLUTION
    return a[(arange(i) + 1) % i]
    # <<< SOLUTION


def flip(a: torch.Tensor, i: int) -> torch.Tensor:
    # >>> SOLUTION
    return a[i - 1 - arange(i)]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Four moves behind every puzzle (and behind pt18):
#     1. Index-relation tables. arange(n)[:, None] OP arange(m) is an (n, m) boolean table whose
#        (r, c) entry is "r OP c": == gives eye, <= gives triu, c < length[r] gives a padding mask
#        (pt18's sequence_mask), r // j and r % j turn a flat position into 2-D coordinates.
#     2. Matmul with a 0/1 table is a selective sum. ones(n) @ a[:, None] sums a; a @ triu(n) sums
#        every prefix. With a one-hot table T (one 1 per row), x @ T is a scatter-add (x[k] lands in
#        the column that row k selects) and T @ x is a gather. pt18 builds bincount and
#        scatter_add exactly this way.
#     3. Integer index tensors reorder, repeat or select: a[(arange(i) + 1) % i] rolls,
#        a[i - 1 - arange(i)] flips, a[arange(i), arange(i)] walks the diagonal. Two index tensors
#        of the same shape are PAIRED (one element per pair); a[idx[:, None], idx] broadcasts them
#        and gives a whole (i, i) block instead.
#     4. where instead of if. A per-element branch becomes where(condition, then, else): the
#        first slot of diff and the two rows of vstack are both "a different rule for some indices".
# * Cost: the table tricks are not free. eye(j) and triu(j) materialise j^2 entries, and cumsum via
#   a @ triu(n) does O(n^2) work and memory where a running sum needs O(n): for n = 100k that is
#   10^10 int64 entries, about 80 GB. Real code uses .sum(), torch.cumsum, torch.diagonal (a
#   strided view, no copy), torch.roll and .flip, and for the one-hot tricks scatter_add_ /
#   index_add_ / bincount (pt03), all O(n). The puzzles train the thinking, not the production
#   code: in an interview, write the clear version, then say what you would use at scale and why.
# * Explaining a one-liner out loud (the skill these train): give the shape of each piece from the
#   inside out, then say what one output entry equals. For cumsum: "triu(n) is (n, n) with a 1 at
#   (r, c) when r <= c. a @ triu(n) is (n,), and entry c is the sum over r of a[r] times [r <= c],
#   so a[0] + ... + a[c]." If you cannot say what out[k] is in one sentence, the line is too
#   clever for real code: split it into named steps.
# * Common bugs: a[:, None] versus a[None, :] (which axis is the row?); a[arange(i) - 1] silently
#   wraps to a[-1] at k = 0 (negative indices are legal), which is why diff needs the where; flip
#   off by one (i - arange(i) indexes out of range); sum_ returning a 0-d scalar instead of (1,).
# * dtype: arange gives int64 and where(q, 1, 0) gives int64, so everything stays integer. Unlike
#   + and *, @ does NOT promote dtypes: sum_ or cumsum of a float tensor raises ("expected m1 and
#   m2 to have the same dtype") because ones(i) and triu(j) are int64. One more reason these
#   puzzles stay on integers (pt18's float puzzles, linspace and heaviside, avoid int tables).
# * Follow-ups: "cumsum without the O(n^2) table and without a loop?" -> not with these rules; in
#   practice torch.cumsum, which GPUs run as a parallel scan (add shifted copies log2(n) times).
#   "Batched diagonal?" -> torch.diagonal(x, dim1=-2, dim2=-1) or einsum("...ii->...i") (np05).
#   "Why is eye(j)[idx] a one-hot encoding?" -> row idx[k] of the identity has a single 1 at
#   column idx[k]; F.one_hot builds the same matrix.
# * Related: pt18 (part II: masks, scatter, buckets), pt03 (gather / scatter_add_ / bincount with
#   the real ops), np04 (indexing drills: paired indices, take_along_axis), np05 (einsum:
#   diagonals, traces and outer products as subscripts).
# <<< HIDE
