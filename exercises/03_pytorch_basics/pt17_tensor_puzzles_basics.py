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


def ones(i: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sum_(a: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def outer(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def diag(a: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def eye(j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def triu(j: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def cumsum(a: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def diff(a: torch.Tensor, i: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def vstack(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def roll(a: torch.Tensor, i: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def flip(a: torch.Tensor, i: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
