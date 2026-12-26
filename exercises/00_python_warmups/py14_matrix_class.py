"""py14 · A Small Matrix Class  (medium · 20 min)

Skills: dunder methods, NotImplemented, @property, @classmethod, input validation   Similar: numpy.ndarray
Why it matters: "implement a small class with operator overloading" is a common live-coding
format. It shows you know Python's data model (how a + b, a @ b and a == b dispatch), input
validation, and returning NotImplemented instead of crashing.

Problem
-------
Implement class Matrix for small dense matrices of numbers stored as a list of rows.

  * Matrix(rows: list[list[float]])
      Validate: at least one row, at least one column, and every row the same length;
      otherwise raise ValueError. Store a copy in the attribute `rows` (a list of lists), so
      later changes to the caller's lists do not affect the matrix.
  * shape -> tuple[int, int]            a read-only property: (number of rows, number of columns)
  * repr(M)                             exactly "Matrix(" + repr of the rows + ")", e.g. "Matrix([[1, 2], [3, 4]])"
  * M == other                          True iff other is a Matrix with equal rows. For a non-Matrix
                                        `other`, return NotImplemented (so M == [[1]] is False).
  * M + other -> Matrix                 element-wise sum; ValueError if shapes differ;
                                        NotImplemented for a non-Matrix (so M + 1 raises TypeError).
  * M @ other -> Matrix                 matrix product; ValueError if M's columns != other's rows;
                                        NotImplemented for a non-Matrix.
  * M.transpose() -> Matrix             a new matrix with rows and columns swapped.
  * Matrix.identity(n) -> Matrix        classmethod: the n x n identity (1 on the diagonal, 0 elsewhere); n >= 1.

No operation modifies its operands; each returns a new Matrix.

Examples
--------
    A = Matrix([[1, 2], [3, 4]])
    A.shape                         ->  (2, 2)
    repr(A)                         ->  'Matrix([[1, 2], [3, 4]])'
    A + A                           ->  Matrix([[2, 4], [6, 8]])
    A @ Matrix([[5], [6]])          ->  Matrix([[17], [39]])
    Matrix([[1, 2, 3]]).transpose() ->  Matrix([[1], [2], [3]])
    Matrix.identity(2)              ->  Matrix([[1, 0], [0, 1]])
    Matrix([[1, 2], [3]])           ->  ValueError

Constraints
-----------
Matrices up to 50 x 50; pure Python (no numpy).

Aim for
-------
Clear validation messages; comprehensions + zip rather than index loops where it reads better.
"""

from __future__ import annotations


class Matrix:
    def __init__(self, rows: list[list[float]]):
        # TODO: your code here
        raise NotImplementedError

    @property
    def shape(self) -> tuple[int, int]:
        # TODO: your code here
        raise NotImplementedError

    def __repr__(self) -> str:
        # TODO: your code here
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def __add__(self, other: Matrix) -> Matrix:
        # TODO: your code here
        raise NotImplementedError

    def __matmul__(self, other: Matrix) -> Matrix:
        # TODO: your code here
        raise NotImplementedError

    def transpose(self) -> Matrix:
        # TODO: your code here
        raise NotImplementedError

    @classmethod
    def identity(cls, n: int) -> Matrix:
        # TODO: your code here
        raise NotImplementedError
