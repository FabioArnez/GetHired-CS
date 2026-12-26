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

# >>> HIDE
HINTS = [
    "__init__: check `rows` is non-empty, rows[0] is non-empty, and all(len(r) == n_cols for r in rows); "
    "then self.rows = [list(r) for r in rows] (a copy of every row, not just the outer list).",
    "Binary dunders: `if not isinstance(other, Matrix): return NotImplemented` first. Python then tries "
    "the other operand, and finally raises TypeError (for +, @) or falls back to identity (for ==).",
    "zip(*self.rows) iterates over columns. Product: [[sum(a * b for a, b in zip(row, col)) "
    "for col in zip(*other.rows)] for row in self.rows].",
]
# <<< HIDE


class Matrix:
    def __init__(self, rows: list[list[float]]):
        # >>> SOLUTION
        if not rows or not rows[0]:
            raise ValueError("a Matrix needs at least one row and one column")
        n_cols = len(rows[0])
        if any(len(r) != n_cols for r in rows):
            raise ValueError(f"all rows must have length {n_cols} (ragged rows given)")
        self.rows = [list(r) for r in rows]  # copy each row: no aliasing with the caller's lists
        # <<< SOLUTION

    @property
    def shape(self) -> tuple[int, int]:
        # >>> SOLUTION
        return len(self.rows), len(self.rows[0])
        # <<< SOLUTION

    def __repr__(self) -> str:
        # >>> SOLUTION
        return f"Matrix({self.rows!r})"  # !r uses repr(); eval(repr(M)) rebuilds M
        # <<< SOLUTION

    def __eq__(self, other: object) -> bool:
        # >>> SOLUTION
        if not isinstance(other, Matrix):
            return NotImplemented  # let Python try other.__eq__, then fall back to `is`
        return self.rows == other.rows
        # <<< SOLUTION

    def __add__(self, other: Matrix) -> Matrix:
        # >>> SOLUTION
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape != other.shape:
            raise ValueError(f"cannot add shapes {self.shape} and {other.shape}")
        return Matrix([[a + b for a, b in zip(r, s)] for r, s in zip(self.rows, other.rows)])
        # <<< SOLUTION

    def __matmul__(self, other: Matrix) -> Matrix:
        # >>> SOLUTION
        if not isinstance(other, Matrix):
            return NotImplemented
        (n, k), (k2, _) = self.shape, other.shape
        if k != k2:
            raise ValueError(f"cannot multiply shapes {self.shape} @ {other.shape}: inner dimensions differ")
        cols = list(zip(*other.rows))  # columns of `other`, computed once, not per row
        return Matrix([[sum(a * b for a, b in zip(row, col)) for col in cols] for row in self.rows])
        # <<< SOLUTION

    def transpose(self) -> Matrix:
        # >>> SOLUTION
        return Matrix([list(col) for col in zip(*self.rows)])
        # <<< SOLUTION

    @classmethod
    def identity(cls, n: int) -> Matrix:
        # >>> SOLUTION
        # cls(...) instead of Matrix(...): a subclass calling identity() gets its own type back.
        return cls([[1 if i == j else 0 for j in range(n)] for i in range(n)])
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: + and transpose are O(n * m); @ is O(n * k * m) (the schoolbook product).
# NotImplemented vs NotImplementedError: returning the NotImplemented singleton from a binary
#   dunder tells Python "I don't know how; ask the other operand" (__radd__, __rmatmul__,
#   the reflected __eq__). If nobody knows, + raises TypeError and == falls back to identity.
#   Raising NotImplementedError instead would crash `M == 3` with an unhelpful error.
# Defining __eq__ sets __hash__ to None: Matrix objects become unhashable (cannot be dict keys
#   or set members). That is correct for a mutable object; a frozen/immutable class would
#   define __hash__ = hash of a tuple of tuples.
# Copying: self.rows = rows would alias the caller's list; self.rows = list(rows) copies only
#   the outer list (the rows are still shared: a shallow copy). Copy each row, or deepcopy.
# @property makes M.shape an attribute-style, read-only computed value (assignment raises
#   AttributeError). @classmethod gets the class as `cls`: alternative constructors
#   (identity, zeros, from_numpy) are the textbook use.
# repr vs str: repr is for developers (ideally eval-able); str falls back to repr if absent.
# Follow-ups interviewers ask:
#   * __radd__ so that sum([A, B, C]) works (sum starts from 0: 0 + A needs A.__radd__ handling 0).
#   * __getitem__ for M[i, j] (the key arrives as a tuple), __iter__, __len__.
#   * Scalar multiplication via __mul__ / __rmul__ (2 * M).
#   * Faster products: loop order i-k-j for cache locality in C; Strassen is O(n^2.81);
#     in practice call BLAS (numpy / torch).
# <<< HIDE
