+++
id = "vec1"
title = "Name the axes: products and einsum"
minutes = 50
tier = "core"
requires = ["arr1", "arr2", "arr3"]
leads_to = ["np05", "np17"]
summary = "Say what a matrix product does to shapes, and write any sum of products by giving each axis a letter."
+++

**After this lesson you can** say the shape of a matrix product before you run it, write a sum of products over any
axes with `np.einsum`, translate such a string to plain loops and back, and count what it costs.

## Start with a guess

`@` is the matrix product. If you have never used it, look at the shapes and guess; a wrong answer is fine.

::: predict
What does this print? `np.ones(shape)` is an array filled with 1, and `@` is the matrix product.

```python
import numpy as np

a = np.ones((2, 3))
b = np.ones((3, 4))
c = a @ b
print(c.shape, int(c[0, 0]))
```

The two inner lengths, 3 and 3, meet and disappear; the outer lengths 2 and 4 stay, so the shape is `(2, 4)`. Every
cell is a sum of 3 products, one for each position along the axis that disappeared. Here each product is 1 * 1, so
the cell is 3.
:::

## What a matrix product does

Take two tables. `a` says how much of each ingredient goes into a recipe: 2 recipes by 3 ingredients. `b` says how
much of each nutrient is in one unit of an ingredient: 3 ingredients by 4 nutrients. How much of each nutrient is in
each recipe? For one recipe and one nutrient you walk along the ingredients, multiply the two amounts, and add up.

```text
a               @   b                    ->   a @ b
(2, 3)              (3, 4)                    (2, 4)
recipe,             ingredient,               recipe,
ingredient          nutrient                  nutrient
     |                 |
     +-- same axis ----+    walked along together, summed, gone
```

So cell `[r, c]` of the result is row r of `a` times column c of `b`, position by position, added up:

```text
(a @ b)[r, c] = a[r, 0] * b[0, c] + a[r, 1] * b[1, c] + a[r, 2] * b[2, c]
```

Do one cell by hand.

::: hand show=a,b,total
`a` has shape (2, 3) and `b` has shape (3, 4). Work out **one cell** of the matrix product `a @ b`: the one in row 1,
column 2 of the result (rows and columns are counted from 0). It is a sum of products. For each product in turn,
click its cell in `a`, then the cell in `b` that it is multiplied by. Begin with the first cell of the row that you
need from `a`. `total` shows the sum so far. You are finished when every product has been added.

```python
import numpy as np

a = np.array([[1, 2, 3], [4, 2, 5]])
b = np.array([[1, 7, 2, 0], [3, 1, 6, 8], [0, 4, 3, 1]])
total = 0
for k in range(3):
    left = a[1, k]  #! pick a[1, k]
    right = b[k, 2]  #! pick b[k, 2]
    total = total + int(left * right)
```

4 * 2 + 2 * 6 + 5 * 3 = 35. In `a` you walked along a row, in `b` down a column. The position k moved in both at the
same time, which is why the two inner lengths have to be equal.
:::

If the right operand has a single axis, there is no column to choose: (2, 3) `@` (3,) gives (2,), one sum per row.

::: note Coming from Matlab or R
In Matlab `*` is the matrix product and `.*` works cell by cell. In NumPy it is the other way round: `*` always works
cell by cell, with broadcasting, and `@` is the matrix product (`%*%` in R). Both may run without an error on the
same square arrays and give different numbers.
:::

## Stacks of matrices

With more than two axes, `@` treats **the last two axes** as the matrix. All axes in front only count matrices, and
they follow the broadcasting rule: align them from the right, a length of 1 stretches.

```text
x              (5, 1, 2, 3)
y                 (6, 3, 4)

in front       (5, 1) and (6,)     stretch to  (5, 6)
last two       (2, 3) @ (3, 4)     gives       (2, 4)

x @ y          (5, 6, 2, 4)
```

That is 30 matrix products in one expression, without a loop. The rule is strict about which two axes it means, and
that catches people out.

::: quiz
`x` has shape (5, 2, 3): one 2 by 3 matrix for each of 5 days. `v` has shape (5, 3): one vector of 3 numbers for each
day. You want, for each day, that day's matrix times that day's vector. What does `x @ v` give?

- [ ] Shape (5, 2), as intended :: That is the result you want. But which axes of `v` does `@` take as the matrix, when `v` has exactly two?
- [ ] Shape (5, 2, 5) :: For that the last two axes of the second array would have to be (3, 5), and `v` is (5, 3).
- [x] An error: the inner lengths differ :: `v` has two axes, so `@` reads it as one matrix with 5 rows and 3 columns, not as 5 vectors. Then 3 meets 5.
- [ ] Shape (5, 2, 3), multiplied cell by cell :: Cell by cell is what `*` does. `@` always sums over the axis that the two matrices share.
---
`(x @ v[:, :, None])[:, :, 0]` works: every vector becomes a matrix with one column, and the column is removed again.
`np.einsum("bnk,bk->bn", x, v)` says directly which axis is the day, and needs neither step.
:::

## Give every axis a letter

`np.einsum` takes a short string that names the axes, then the arrays. For the days above:

```text
np.einsum("bnk,bk->bn", x, v)

x has the axes b, n, k        (5, 2, 3)
v has the axes b, k           (5, 3)
the result has the axes b, n  (5, 2)
```

Four rules say everything about such a string:

1. **Name.** Every axis of every input gets one letter. A comma separates the inputs.
2. **Match.** One letter stands for one position. Where it appears in two inputs, both are read at the same
   position, and the numbers are multiplied.
3. **Keep.** The letters after `->` are the axes of the result, in the order in which you write them.
4. **Sum.** A letter that is missing after `->` is summed over.

The letters themselves mean nothing: `"bnk,bk->bn"` and `"dxy,dy->dx"` are the same instruction. Choose letters that
remind you of the axes.

### The string is a set of loops

To check a string, or to read somebody else's, write it as loops: **one loop per letter**, and in the middle one line
that you copy from the string.

```python
import numpy as np

def one_vector_per_matrix(x, v):          # "bnk,bk->bn"
    B, N, K = x.shape
    out = np.zeros((B, N))                # the letters on the right
    for b in range(B):
        for n in range(N):
            for k in range(K):            # not on the right: summed
                out[b, n] += x[b, n, k] * v[b, k]
    return out
```

The brackets are the string: `x[b, n, k]`, `v[b, k]`, `out[b, n]`. Here are some more, for `x` of shape (2, 3):

| string | the line in the middle | result | without einsum |
|---|---|---|---|
| `"ij->ji"` | `out[j, i] += x[i, j]` | (3, 2) | `x.T` |
| `"ij->j"` | `out[j] += x[i, j]` | (3,) | `x.sum(axis=0)` |
| `"ij,j->i"` | `out[i] += x[i, j] * w[j]` | (2,) | `x @ w` |
| `"ij,i->ij"` | `out[i, j] += x[i, j] * v[i]` | (2, 3) | `x * v[:, None]` |
| `"ij,jk->ik"` | `out[i, k] += x[i, j] * y[j, k]` | (2, 4) for `y` (3, 4) | `x @ y` |

In the first and the fourth row no letter is missing on the right, so nothing is summed: every cell receives one
number. The rules also cover a letter that is written twice **within one** input. Work out from the loops what that
reads; np05 will ask you.

::: trace table=x,w,out
The loops for `"ij,j->i"`: `i` is kept, `j` is summed. Watch which cells are read and which cell of `out` grows. The
last line lets `einsum` do the same.

```python
import numpy as np

x = np.array([[1, 2, 3], [4, 5, 6]])
w = np.array([2, 3, 1])
out = np.zeros(2, dtype=int)
for i in range(2):
    for j in range(3):
        out[i] += x[i, j] * w[j]  #? int(out[i])
same = np.einsum("ij,j->i", x, w).tolist()  #? same
```

While `j` ran, the program stayed in one cell of `out`: that is what "summed over" means. When `i` moved on, a new
cell began: that is what "kept" means.
:::

::: predict
Do it on paper: which letter is summed, and which numbers does each cell of the result collect?

```python
import numpy as np

x = np.array([[1, 2, 3], [4, 5, 6]])
w = np.array([1, 10])
print(np.einsum("ij,i->j", x, w).tolist())
```

`j` is kept, so there are 3 numbers. `i` is summed: each column collects `1 * (row 0) + 10 * (row 1)`, that is
1 + 40, 2 + 50 and 3 + 60. If you got two rows, you kept `i` as well; that would be `"ij,i->ij"`.
:::

::: quiz
Which string makes `np.einsum(string, x, w)` compute the same as these loops?

```python
B, T, C = x.shape
out = np.zeros((T, C))
for b in range(B):
    for t in range(T):
        for c in range(C):
            out[t, c] += x[b, t, c] * w[b]
```

- [ ] `"btc,b->btc"` :: With `b` on the right every product stays in a cell of its own. What do the loops do with the products for different `b`?
- [ ] `"btc,t->bc"` :: Look at the index of `w` in the loops, and at the indexes of `out`.
- [ ] `"btc,b->ct"` :: The letters are the right ones. Their order on the right is the order of the axes, so what shape would this give?
- [x] `"btc,b->tc"` :: Copied from the brackets: `x[b, t, c]`, `w[b]`, `out[t, c]`. The letter `b` is missing on the right, so it is summed.
:::

More than two inputs work the same way: all numbers read in one round are multiplied together.

::: predict
All numbers are 1, so a cell of the result counts how many products were added up in it.

```python
import numpy as np

x = np.ones((2, 3, 4))
y = np.ones((4, 5))
z = np.ones(3)
out = np.einsum("abc,cd,b->ad", x, y, z)
print(out.shape, int(out[0, 0]))
```

Read the lengths off the inputs: a is 2, b is 3, c is 4, d is 5. The result keeps a and d: `(2, 5)`. The letters b
and c are missing on the right, so each cell adds up 3 * 4 = 12 products.
:::

One more advantage: the string is checked. If a letter has length 3 in one input and 4 in another, `einsum` raises a
ValueError. Only a length of 1 passes, because it stretches as in broadcasting.

## What it costs

Count the loops: the work is **the product of the lengths of all different letters**, kept or summed. For
`"nk,km->nm"` with shapes (100, 50) and (50, 20) that is 100 * 50 * 20 = 100,000 multiplications.

With three inputs, the order in which you combine them matters. Take `a` (n, k), `b` (k, m) and a vector `v` (m,):

```text
(a @ b) @ v      n * k * m   for a @ b, a whole matrix     then  n * m
a @ (b @ v)      k * m       for b @ v, one vector         then  n * k
```

Both give the same numbers up to rounding. The second never builds the large (n, m) matrix. And one `einsum` over
three inputs is by default one set of loops over all letters, unless you allow it to split the work.

```python run
import time
import numpy as np

rng = np.random.default_rng(0)
a, b, v = rng.random((400, 500)), rng.random((500, 600)), rng.random(600)

plans = {
    "(a @ b) @ v": lambda: (a @ b) @ v,
    "a @ (b @ v)": lambda: a @ (b @ v),
    "einsum, one set of loops": lambda: np.einsum("nk,km,m->n", a, b, v),
    "einsum, optimize=True": lambda: np.einsum("nk,km,m->n", a, b, v, optimize=True),
}
for name, plan in plans.items():
    start = time.perf_counter()
    plan()
    print(f"{name:26} {(time.perf_counter() - start) * 1000:8.2f} ms")
```

For a plain matrix product, `@` is the better choice: it is short, and it calls a library that is tuned for exactly
that. Use `einsum` when `@` would need extra transposes or added axes, or when the names make the line easier to
check.

::: quiz
`a` has shape (100, 200), `b` has shape (200, 500) and `v` has shape (500,). Roughly how many multiplications does
`a @ b @ v` take?

- [ ] 120,000, because each number in `a` and `b` is used once :: Python works from left to right, so it starts with `a @ b`. How many products are in one cell of that, and how many cells are there?
- [x] 10 million; brackets could bring it down to 120,000 :: `a @ b` comes first: 100 * 200 * 500. With `a @ (b @ v)` it is 200 * 500 + 100 * 200.
- [ ] 10 million, and brackets cannot change that, as the result is the same :: The result is the same, but the arrays built on the way are not. What is the shape of `b @ v`?
- [ ] 100, one for each number in the result :: Every number in the result is a sum over many products. Count those too.
:::

## Your turn

::: arrange
Two orders list how many of each of three parts they need, and each part has a weight in grams. Print the total
weight of each order, then the number of the heaviest order.

```python
import numpy as np
orders = np.array([[2, 0, 1], [1, 3, 0]])
grams = np.array([10, 5, 40])
per_order = np.einsum("op,p->o", orders, grams)
heaviest = per_order.argmax()
print(per_order.tolist(), int(heaviest))
```
:::

::: exercise lvec01 complete
Shopping baskets, price lists and visits: three tables that share axes. Name the axes of each table before you fill
in the two lines.
:::

::: exercise lvec02 write
Three arrays again, now one of them with three axes. Write down the letters of each input, then cross out those that
the result does not have.
:::

::: explain
In `np.einsum("nk,km->nm", a, b)` the letter k stands on the left and not on the right. What does that mean for each
cell of the result, and what would `"nk,km->nkm"` give instead?
---
The missing k is summed over: cell (n, m) adds up the products `a[n, k] * b[k, m]` for every k, which is the matrix
product. With k on the right nothing is added: every product stays in a cell of its own, in an array of shape
(n, k, m), which is larger by the length of k. Summing that array over its middle axis gives the matrix product again.
:::

## How to recognize it

Reach for a product with named axes when a task says "for every ... and every ..., multiply and add up": a total
cost, a score, a weighted sum, a similarity. First write the axes of each input and of the result. An axis that is in
the inputs and not in the result is summed. An axis that is in two inputs **and** in the result is matched, like the
day above.

It does not apply when the numbers are combined in another way than multiplying and adding. The largest product
or the smallest difference needs broadcasting followed by a reduction, as in the lesson "Shapes that stretch:
broadcasting".

In the gym, np05 (Einsum Drills) asks for seven small functions, one string each. One of them needs `...` in the
string, which stands for all axes in front, however many there are. np17 (Attention in NumPy) is built around two
stacked matrix products: say the shapes of both aloud before you write the first line.
