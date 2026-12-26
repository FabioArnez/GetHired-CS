"""pt18 · Tensor Puzzles II: Masks, Scatter and Buckets  (hard · 40 min)

Skills: one-hot tables as gather / scatter-add, padding masks, cumsum tricks, flat indices, where
Similar: Tensor Puzzles 12 to 21 (srush/Tensor-Puzzles)
Why it matters: masks, scatter-adds and bucketing are the loop-free forms of "if", "add each
item into its group" and "which bin is this in?". They run through ML code: padding masks for
variable-length sequences, token or action histograms, segment sums in graph networks and
object-centric world models, discretising continuous actions, depths or returns into bins.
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


def compress(g: torch.Tensor, v: torch.Tensor, i: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def pad_to(a: torch.Tensor, i: int, j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sequence_mask(values: torch.Tensor, length: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def bincount(a: torch.Tensor, j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def scatter_add(values: torch.Tensor, link: torch.Tensor, j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def flatten(a: torch.Tensor, i: int, j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def linspace(i: torch.Tensor, j: torch.Tensor, n: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def heaviside(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def repeat(a: torch.Tensor, d: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def bucketize(v: torch.Tensor, boundaries: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
