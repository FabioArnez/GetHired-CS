+++
id = "vec6"
title = "Solve, factor, project"
minutes = 50
tier = "deep"
requires = ["arr1", "arr2", "vec1"]
leads_to = ["np07", "np10", "np19", "np23"]
summary = "Solve a small system by hand, say why nobody inverts a matrix, and read least squares and an SVD as pictures."
+++

**After this lesson you can** solve a small system of equations by elimination and say why the largest pivot is taken,
explain why one solves and does not invert, find the closest answer when no exact one exists, and say what an SVD
tells you about a table of numbers.

## Start with a guess

You may have met `A @ x` in a linear algebra course as "row times column". Guess first; a wrong answer is fine.

::: predict
What are the two lines?

```python
import numpy as np

A = np.array([[1, 3], [2, 1], [0, 4]])
x = np.array([2, 1])
print((A @ x).tolist())
print((2 * A[:, 0] + 1 * A[:, 1]).tolist())
```

Both print the same. Row by row: 1 * 2 + 3 * 1 = 5, then 2 * 2 + 1 * 1 = 5, then 0 * 2 + 4 * 1 = 4. Column by column:
two times the first column plus one time the second. The product is a mixture of the columns, and `x` holds the
amounts.
:::

## What `A @ x = b` asks

Read by rows, `A @ x = b` is a list of equations. Read by columns, it is one question: **which mixture of the columns of
`A` gives `b`?** `A` has shape (n, k), `x` holds k amounts, `b` holds n numbers. The second reading tells you at once
what can go wrong:

- **No mixture gives `b`.** Typical when there are more equations than unknowns (n > k). Then you ask for the closest
  mixture; that is the second half of this lesson.
- **Several mixtures give `b`.** One column is itself a mixture of others, so amounts can be traded between them.
- **Exactly one mixture for every `b`.** Then `A` is square and called **invertible**. A square matrix without this
  property is **singular**, for example the one with the columns [1, 2] and [2, 4]: all its mixtures lie on one line.

## Elimination: make a triangle, then read it off

Two equations, written as rows with the right-hand side at the end:

```text
 x0  x1 |  b                    x0  x1 |  b                       x0  x1 |  b
  1   3 | 11     swap rows       2   4 | 16     row 1 minus        2   4 | 16
  2   4 | 16     ------->        1   3 | 11     1/2 * row 0        0   1 |  3
                                                ------->
```

The last row says `x1 = 3`. Put that into the row above: `2 * x0 + 4 * 3 = 16`, so `x0 = 2`. Four steps, repeated for
every column:

1. **Pivot**: among the rows that are not finished yet, find the entry with the largest absolute value in this column.
2. **Swap**: bring its row to the top of the unfinished rows. That row is now finished.
3. **Eliminate**: subtract multiples of it from the rows below, so that they get a 0 in this column.
4. **Substitute back**: when a triangle is left, the last row has one unknown. Solve it and work upwards.

::: hand show=M,x labels=M[eq,col]
Solve these three equations by elimination. Each row of `M` is one equation: the numbers in front of x0, x1 and x2, then
the right-hand side b. First click the **pivot** of column x0, then the pivot of column x1. The pivot is the entry with the
largest absolute value in the column, among the rows that have not been a pivot row yet. After each click its row is
swapped to the top of the unfinished rows and the column below it is cleared for you. When the triangle is there, click the
cells of `x` in the order in which the unknowns can be worked out. You are finished when all three are known.

```python
import numpy as np

col = ["x0", "x1", "x2", "b"]
eq = ["A", "B", "C"]
M = np.array([[2.0, 3, 1, 11], [4, 4, -4, 8], [1, -1, 1, 4]])
x = ["?", "?", "?"]
for k in range(2):
    p = k + int(np.abs(M[k:, k]).argmax())
    top, low = M[k].copy(), M[p].copy()  #! pick M[p, k]
    M[k], M[p] = low, top
    eq[k], eq[p] = eq[p], eq[k]
    for r in range(k + 1, 3):
        M[r] = M[r] - M[r, k] / M[k, k] * M[k]
for i in (2, 1, 0):
    rest = M[i, 3] - sum(M[i, j] * x[j] for j in range(i + 1, 3))
    x[i] = float(rest / M[i, i])  #! pick x[i]
```

In the second column the 4 of the first pivot row did not count, because that row was finished, and -2 beat 1 because
only the size matters. The result is x0 = 3, x1 = 1, x2 = 2; put it into the three equations to check.
:::

**Why the largest?** The pivot is what you divide by. A pivot of 0 cannot be used at all, and a tiny one is nearly as
bad: the multiples become enormous, and the digits of the other rows are lost when the enormous numbers are rounded.
The same two equations, once with a pivot of 1e-20 and once with a pivot of 1:

```python run
def solve_two(first, second):
    a, b, e = first                    # a * x0 + b * x1 = e, used as the pivot row
    c, d, f = second                   # c * x0 + d * x1 = f
    times = c / a
    x1 = (f - times * e) / (d - times * b)
    x0 = (e - b * x1) / a
    return x0, x1

tiny = (1e-20, 1.0, 1.0)
plain = (1.0, 1.0, 2.0)
print("tiny pivot :", solve_two(tiny, plain))
print("large pivot:", solve_two(plain, tiny))    # both should be very close to (1, 1)
```

Nothing is wrong with the equations. The first order of the rows computes `2 - 1e20`, in which a float has no room left
for the 2.

## Why you solve and do not invert

On paper the solution of `A @ x = b` is "the inverse of A times b". In code you write `np.linalg.solve(A, b)`, for two
reasons.

**Work.** Elimination takes about n³ / 3 multiply-and-add steps, plus about n² for one right-hand side. The inverse
answers n questions at once, one for every column of the identity matrix, and takes about n³ steps: three times as
many, and you asked only one question.

**Accuracy.** `solve` returns an `x` that satisfies the equations almost to the last digit a float has. The rounding
errors in a computed inverse can be much larger, and multiplying by `b` does not remove them. Measure both:

```python run
import time
import numpy as np

rng = np.random.default_rng(0)
A, b = rng.standard_normal((1200, 1200)), rng.standard_normal(1200)
start = time.perf_counter()
np.linalg.solve(A, b)
middle = time.perf_counter()
np.linalg.inv(A) @ b
end = time.perf_counter()
print(f"time    solve {(middle - start) * 1000:.0f} ms, inverse {(end - middle) * 1000:.0f} ms")

A = np.vander(np.linspace(1, 2, 12))          # (12, 12): powers of 12 numbers, a delicate matrix
b = A @ np.ones(12)                           # (12,): built so that the exact solution is all ones
for name, x in (("solve  ", np.linalg.solve(A, b)), ("inverse", np.linalg.inv(A) @ b)):
    print(name, "largest error in A @ x - b:", np.abs(A @ x - b).max())
```

The times depend on the machine; the inverse is usually two to three times slower. The errors differ by a factor of
many billions: near 1e-13 for `solve` and near 0.03 for the inverse.

## Triangles are easy, so matrices are taken apart

A system whose numbers form a triangle needs no elimination. Start at the end that has a single unknown:

```text
2 * x0                          =  6        x0 = 6 / 2 = 3
1 * x0 + 4 * x1                 = 11        x1 = (11 - 3) / 4 = 2
3 * x0 + 2 * x1 + 5 * x2        = 18        x2 = (18 - 9 - 4) / 5 = 1
```

This is a **lower triangular** system, solved from the top. An upper triangular one is solved from the bottom. Either
costs about n² / 2 steps, next to nothing compared with n³ / 3.

So one writes a matrix once as a product of easy ones, a **factorisation**, and keeps the factors. Every further
right-hand side then costs only triangular solves.

| name | works for | the factors | typical use |
|---|---|---|---|
| LU | invertible square matrices, rows swapped as needed | lower triangle times upper triangle | `np.linalg.solve` |
| Cholesky | symmetric positive definite matrices | `L @ L.T`, L a lower triangle | covariance matrices, half the work of LU |
| QR | every matrix, mostly tall ones | perpendicular columns times upper triangle | least squares |
| SVD | every matrix | rotate, stretch, rotate | which directions matter |

LU is elimination with a memory: the triangle that is left is the upper factor, and the multiples you subtracted fill
the lower one. **Positive definite** means that `v @ S @ v` is above 0 for every vector `v` that is not all zeros; a
covariance matrix has this property when the data vary in every direction. A last gift of triangles: the determinant is
the product of the diagonal, so its logarithm is a plain sum.

::: quiz
The same matrix `A` of shape (500, 500) must be solved for 1000 right-hand sides that arrive one after the other. What is
the best plan?

- [ ] Compute `np.linalg.inv(A)` once and multiply it by each right-hand side :: Paying once is the right idea. But the inverse costs three times an elimination and loses digits. What else could you keep?
- [ ] Call `np.linalg.solve(A, b)` for each of them :: Accurate, but every call eliminates the same matrix again, at n³ / 3 steps each.
- [x] Factorise `A` once, then do two triangular solves for each :: One elimination for all of them, then about n² steps for each right-hand side, with the accuracy of `solve`.
- [ ] Use Cramer's rule, with one determinant per unknown :: A determinant costs as much as an elimination, and this needs 500 new ones for every right-hand side.
:::

## No exact answer? Take the closest one

With 100 measurements and 2 unknowns, no mixture of the 2 columns hits all 100 numbers. **Least squares** asks for the
mixture that is closest: the one whose errors have the smallest sum of squares.

Start with a single column `a`. The mixtures are the multiples `x * a`, all on one line. The closest point to `b` on that
line is straight below `b`, where the leftover is **perpendicular** to `a`:

```text
              b
            / |
          /   |   rest = b - part, perpendicular to a
        /     |
      0-------+------------>  a
         part = x * a
```

Two arrays are perpendicular when their dot product is 0. So `a @ (b - x * a) = 0`, which gives

```text
x = (a @ b) / (a @ a)
```

This is called the **projection** of `b` onto `a`: `part` is the shadow of `b` on the line, `rest` is what `a` cannot
explain.

::: trace
Project `b` onto `a`, check with a dot product that the rest is perpendicular, and compare with another multiple.

```python
import numpy as np

a = np.array([1.0, 2.0, 2.0])
b = np.array([4.0, 1.0, 6.0])
x = float(a @ b) / float(a @ a)  #? x
part = x * a
rest = b - part  #? rest
dot = float(a @ rest)  #? dot
size = float(rest @ rest)
other = b - 1.5 * a
worse = float(other @ other)
```

`size` is the smallest sum of squares that any multiple of `a` can reach. With 1.5 in place of 2 it is larger, and so
it is with every other number.
:::

::: predict
A constant is fitted to four measurements: a projection onto a column of ones. What are the two lines?

```python
import numpy as np

ones = np.ones(4)
b = np.array([2, 4, 9, 5])
x = float(ones @ b) / float(ones @ ones)
print(x)
print(float(ones @ (b - x * ones)))
```

`ones @ b` is the sum, 20, and `ones @ ones` is the count, 4. The best constant is the average, 5.0. The leftovers -3, -1,
4 and 0 add up to 0.0, which is what "perpendicular to a column of ones" means.
:::

**Several columns.** The same condition holds for each of them: the rest must be perpendicular to **every** column. That is
one equation per unknown, a small square system known as the normal equations. `np.linalg.lstsq` finds the same answer
without forming that system, which saves digits. The gym exercise on linear regression (np07)
puts both to work.

One case needs no system at all. When the columns are perpendicular to each other, each amount can be worked out as if
its column were alone, and the parts add up. If the columns also have length 1 they are called **orthonormal**, and
even the division by `a @ a` disappears. This is why so many methods first look for perpendicular directions.

::: quiz
Someone projects `v = [2, 2]` onto the direction [1, 0], which gives [2, 0], and onto the direction [1, 1], which gives
[2, 2]. Then they add the two parts and get [4, 2], although they expected `v` itself. What went wrong?

- [ ] The directions must be scaled to length 1 first :: A projection divides by the squared length, so scaling changes nothing. Try [1, 0] and [5, 5]: the parts are the same.
- [ ] `v` cannot be made from these two directions :: It can: 0 times the first plus 2 times the second.
- [x] The two directions are not perpendicular, so the parts overlap :: [1, 1] already contains a piece of [1, 0], and that piece is counted twice. Parts add up only for perpendicular directions.
- [ ] A projection only works with a single direction :: With [1, 0] and [0, 1] the two parts do add up to `v`. What do those two have that these lack?
:::

## What an SVD says

The **singular value decomposition** takes any matrix apart: `U, s, Vt = np.linalg.svd(A, full_matrices=False)`. For `A` of
shape (500, 4), `U` has shape (500, 4), `s` has shape (4,) and `Vt` has shape (4, 4). Applied to a vector `x`, the three
factors say what `A` does, step by step:

```text
x  (4,)  --- Vt ---->  (4,)  ------ s ------>  (4,)  --- U ---->  A @ x  (500,)
             rotate          stretch each              rotate into
                             coordinate                the output space

a circle     circle          ellipse                   the same ellipse, turned
```

Every matrix does this and nothing more: **rotate** (perhaps with a reflection), **stretch** along perpendicular
directions, **rotate**. The stretches in `s` are the **singular values**, never negative and sorted with the largest
first.

Now think of `A` as a table of 500 examples with 4 numbers each. The rows of `Vt` are perpendicular directions in the
space of those 4 numbers, and the squared singular value says how much of the table lies along each: the squares of `s`
add up to the sum of all squared entries of `A`. With `s = [10, 3, 0.1, 0.1]`, the first two directions carry 109 of
109.02. Keep those two and you have the closest table that two directions can make. That is what is meant by "the data
are nearly two-dimensional", even if all four columns are full of numbers.

```python run
import numpy as np

rng = np.random.default_rng(0)
causes = rng.standard_normal((200, 2))                       # (200, 2): two hidden causes per row
mix = np.array([[1, 2, 0, 1, 3, 1],
                [0, 1, 4, 1, 0, 2]])                         # (2, 6): how they show in 6 columns
table = causes @ mix + 0.1 * rng.standard_normal((200, 6))   # (200, 6): plus a little noise
print(np.linalg.svd(table, compute_uv=False).round(1))       # (6,): how many large ones?
```

Two values stand out, one for each hidden cause. Add a third row to `mix` and a third column to `causes`, and run it again.

The singular values also say how delicate a system is. The largest divided by the smallest is the **condition number**: if
it is 1e14, a small relative error in `b` can come back up to 1e14 times larger in `x`, whichever method you use.

::: quiz
A table of shape (500, 4) has the singular values 10, 3, 0.1 and 0.1. What does that tell you?

- [ ] Two of the four columns can be deleted without much loss :: The directions are mixtures of all four columns. It may well be that no single column can be spared.
- [x] Two directions, each a mixture of the columns, carry almost the whole table :: Their squares add up to 109 of 109.02 in total. Two numbers per row describe the table nearly completely.
- [ ] Nothing is redundant, because all four values are above 0 :: Strictly, four directions are in use. But compare the sizes: the last two are what a little noise looks like.
- [ ] The first two rows are the important ones :: Singular values belong to directions, not to rows. Shuffling the rows leaves them unchanged.
:::

## What it costs

| operation | steps, about |
|---|---|
| one triangular solve | n² / 2 |
| Cholesky | n³ / 6 |
| LU, or `np.linalg.solve` with one right-hand side | n³ / 3 |
| inverse | n³ |
| least squares or SVD of an (n, k) table with n > k | a multiple of n * k²; the SVD has the largest factor |

## Your turn

::: arrange
A spring stretches in proportion to its load. Find the best factor for three measurements by projection, then print the
errors that are left.

```python
import numpy as np
load = np.array([1.0, 1.0, 2.0])
stretch = np.array([1.0, 3.0, 4.0])
factor = (load @ stretch) / (load @ load)
errors = stretch - factor * load
print(errors.tolist())
```
:::

::: exercise lvec11 complete
A chain of equations, each with two unknowns at most. Find the end of the chain at which you can start.
:::

::: exercise lvec12 write
Split a vector into the part that some known directions explain and the rest. The directions are perpendicular, but
their lengths are not 1.
:::

::: explain
At the best least-squares fit, the error is perpendicular to every column of the matrix. Why must that be so?
---
If the error had a part along one of the columns, using a little more or a little less of that column would remove that
part and leave a shorter error, so the fit was not the best yet. When the dot product with every column is 0, no change
of the amounts can shorten the error any more. That gives one equation per unknown, which is how the fit is computed.
:::

## How to recognise it

"Invert this matrix" in an interview is nearly always a request to solve something: ask what the inverse will be
multiplied by, and offer a factorisation. "Fit" with squared errors is a projection. "How many dimensions does this really
have?" is a question for singular values. If the matrix is diagonal, triangular or has orthonormal columns, say so before
you call any solver: the answer is then one pass or one product.

In the gym, np23 (Matrix Inversion with Gauss–Jordan and Partial Pivoting) turns elimination into code, np19 (Gaussians:
Log-Density via Cholesky and KL Divergence) lives on triangular systems, np07 (Linear Regression: Closed Form, Ridge,
Gradient Descent) is least squares, and np10 (PCA via SVD and Whitening) reads directions off an SVD.
