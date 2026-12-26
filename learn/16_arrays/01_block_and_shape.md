+++
id = "arr1"
title = "One block of numbers and a shape"
minutes = 45
tier = "core"
requires = ["pyds1"]
leads_to = []
summary = "Know what a reshape, a transpose and a slice do, and which of them share memory with the original."
+++

**After this lesson you can** say what a reshape, a transpose and a slice do to an array, tell a view from a copy,
and work out where any element sits in memory.

## Start with a guess

If you know Python lists, you have an expectation for the program below. Guess first; a wrong answer is fine, and
this one surprises most people.

::: predict
What does this print?

```python
import numpy as np

x = np.array([1, 2, 3, 4, 5, 6])
part = x[0:3]
part[0] = 99
print(x[0])
```

Slicing a Python list makes a new list, so there the answer would be 1. Slicing an array makes no new numbers:
`part` is a second way to look at the first three numbers of `x`. Writing through `part` writes into `x`.
:::

## What an array is

A Python list holds references to objects that may lie anywhere in memory and may have different types. A NumPy
array is much plainer. It is **one block of memory** filled with numbers of **one type**, plus a short description
of how to read that block:

- the **dtype**: the type every element has (`int64`, `float64`, `bool`);
- the **shape**: a tuple with one length per axis. `(2, 3)` means 2 rows of 3.

```python run
import numpy as np

a = np.array([[1, 2, 3], [4, 5, 6]])
print(a.shape, a.dtype, a.size)   # size: how many elements there are in all
print(a[1, 2])                    # row 1, column 2: one pair of brackets, a comma between the axes
print(a[1])                       # a whole row
print(a[:, 2])                    # a whole column: ":" means "everything along this axis"
```

The restriction to one type and one block is what you get speed for. An operation on whole arrays runs in compiled
code over neighbouring numbers, without looking at a Python object for each one.

```python run
import time
import numpy as np

nums = list(range(1_000_000))
x = np.arange(1_000_000)

start = time.perf_counter()
doubled = [2 * v for v in nums]
print(f"list:  {(time.perf_counter() - start) * 1000:.1f} ms")

start = time.perf_counter()
doubled = 2 * x
print(f"array: {(time.perf_counter() - start) * 1000:.1f} ms")
```

## Rows first: how a shape reads the block

The block itself has no rows. It is one long line of numbers, and the shape says how to cut it. NumPy cuts it
**rows first**: the last axis runs fastest.

```text
the block         10 11 12 13 14 15 16 17 18 19 20 21

shape (3, 4)      10 11 12 13        element [r, c] is number r * 4 + c of the block
                  14 15 16 17
                  18 19 20 21

shape (2, 6)      10 11 12 13 14 15        element [r, c] is number r * 6 + c
                  16 17 18 19 20 21
```

So one step to the right moves one number along the block, and one step down skips a whole row. Work it out by hand
once and you will not have to think about it again.

::: hand show=x
The 12 numbers of `x` are read with the shape (3, 4), rows first. Click the cells of `x` that make up **column 1**
of that grid (columns are counted from 0), from the top row to the bottom row.

```python
import numpy as np

x = np.arange(10, 22)
columns = 4
c = 1
for r in range(3):
    value = x[r * columns + c]  #! pick x[r * columns + c]
```

Row r starts at position r * 4, and column 1 is one further: positions 1, 5 and 9. A column is spread over the
whole block, one number out of every four.
:::

## Reshape and transpose are different things

**Reshape** keeps the block in the same order and cuts it differently. The number of elements must stay the same. One
length may be written as `-1`, which means "work this one out": 12 numbers with `reshape(-1, 6)` give shape (2, 6).

**Transpose** (`a.T`) swaps the axes: element `[r, c]` of the result is element `[c, r]` of the original. Rows become
columns.

Both turn a (2, 3) array into a (3, 2) array, and they give different results. Mixing them up is the most common
shape mistake there is, because the shapes come out right and the numbers are silently wrong.

::: trace
Watch the values, then the note under each new array that says whose memory it uses.

```python
import numpy as np

x = np.array([1, 2, 3, 4, 5, 6])
a = x.reshape(2, 3)
t = a.T
b = a.reshape(3, 2)
first_of_t = t[0].tolist()  #? first_of_t
first_of_b = b[0].tolist()  #? first_of_b
a[0, 1] = 50
same = bool(t[1, 0] == 50)  #? same
```

`t` took its first row from the first column of `a`; `b` went on reading in the old order. The write to `a[0, 1]`
showed up in all four arrays, because there is only one block of numbers.
:::

::: quiz
`a` has shape (2, 3). A colleague needs its columns as rows and writes `a.reshape(3, 2)`. What do they get?

- [ ] The columns as rows, as intended :: Check with numbers: for `[[1, 2, 3], [4, 5, 6]]`, what is the first row of the reshaped array?
- [ ] An error, because the shape does not fit :: 3 * 2 is 6 and there are 6 numbers, so the reshape is allowed. That is why this mistake goes unnoticed.
- [x] An array of the right shape with the numbers in the wrong places :: Reshape keeps the reading order, so its first row is `[1, 2]`. The first column was `[1, 4]`, which `a.T` would give.
- [ ] An array whose missing numbers are filled with 0 :: Nothing is missing: reshape never adds or drops numbers.
:::

::: predict
Write the 6 numbers down in their grid before you answer.

```python
import numpy as np

a = np.arange(6).reshape(2, 3)
print(a.T.tolist())
```

`a` is `[[0, 1, 2], [3, 4, 5]]`. Its columns are 0 and 3, then 1 and 4, then 2 and 5, and those are the rows of the
transpose.
:::

## View or copy?

An array that shares its block with another one is called a **view**. Making a view costs nothing, whatever the size:
only the description is new. The price is that a write through one shows in the other. The rule to remember:

1. **Regular pieces are views.** A slice (`x[2:5]`, `a[:, 0]`, `a[1]`), a reshape and a transpose describe a regular
   pattern in the block, so no numbers move.
2. **Picked pieces are copies.** Indexing with a list or array of positions (`x[[4, 0, 0]]`) or with an array of
   True and False (`x[x > 3]`) can pick anything in any order, so the result is a new block.
3. **Results of arithmetic are copies.** `x + 1` is a new array. `x += 1` writes into the old one.
4. **`x.copy()` is a copy**, and it is how you say that you mean to change something without touching the original.

One exception to know: a reshape has to copy when no regular pattern fits, for example after a transpose
(`a.T.reshape(-1)`). When it matters, ask: `np.shares_memory(x, y)`.

::: trace
Three arrays are taken from `x`. Predict what a write does to each of them.

```python
import numpy as np

x = np.array([5, 6, 7, 8])
view = x[1:3]
picked = x[[1, 2]]
plus = x + 0
x[1] = 60
v = int(view[0])  #? v
p = int(picked[0])  #? p
view[1] = 70
last = x.tolist()  #? last
```

Only `view` saw the change, and only a write through `view` reached `x`. `picked` and `plus` have blocks of their
own.
:::

::: quiz
A function receives the array `x` and must not change it. Which body breaks that promise?

- [ ] `y = x[x > 0]` then `y[0] = 0` :: Indexing with True and False picks elements into a new block. The write goes to that new block.
- [ ] `y = x * 1` then `y[0] = 0` :: Arithmetic always gives a new array, even when it multiplies by 1.
- [x] `y = x[1:]` then `y -= y[0]` :: A slice is a view, and `-=` writes into it. The caller's array has changed.
- [ ] `y = x[1:]` then `y = y - y[0]` :: The slice is a view, but the subtraction makes a new array and only moves the name `y` to it.
:::

## One type for all

Every element has the array's dtype, and an array never changes its dtype because of what you write into it.

::: predict
Two lines of output. Think about what each array can hold.

```python
import numpy as np

counts = np.array([1, 2, 3])
counts[0] = 2.9
print(int(counts[0]))
mixed = np.array([1, 2, 3.5])
print(mixed.dtype)
```

`counts` was made from integers, so it holds integers: 2.9 is cut to 2 without a warning. When an array is created
from mixed numbers, NumPy picks the one type that can hold them all, here `float64`.
:::

If you are about to store fractions, start with floats: `np.zeros(3)` is float already, and `counts.astype(float)`
returns a float copy. With an integer array, `counts /= 2` raises an error rather than cutting the results.

::: note Coming from Matlab, R or Fortran
Those languages store arrays columns first, so a reshape reads down the columns. NumPy and PyTorch read along the
rows. Indexes start at 0, and a slice `a[0:3]` leaves out position 3. The biggest change is that a slice is a view.
:::

## What it costs

- **A view** (slice, reshape, transpose): O(1), no matter how large the array is.
- **A copy, or any arithmetic on n elements**: O(n) time and O(n) new memory.
- **A Python loop over an array**: also O(n), but slower than the same loop over a list, because every element has to
  be wrapped in a Python object on its way out. If you write a loop over elements, look for the whole-array operation
  that replaces it.

## Your turn

::: arrange
Four measurements were taken at each of three stations and written station by station into one flat array. Print the
last measurement of every station.

```python
import numpy as np
flat = np.arange(12)
per_station = flat.reshape(3, 4)
last = per_station[:, -1]
print(last.tolist())
```
:::

::: exercise larr01 complete
A long signal is cut into frames of equal length. Fill in the two missing steps: drop the incomplete end, then let a
new shape do the cutting.
:::

::: exercise larr02 write
Numbers of several channels arrive mixed: one from each channel in turn. Sort them out with a shape, and decide
whether the result may share memory with its input.
:::

::: explain
`a.reshape(3, 2)` and `a.T` both turn a (2, 3) array into a (3, 2) array. How do they differ, and why can neither of
them take longer for a larger array?
---
A reshape keeps the numbers in their reading order and starts a new row after every 2 of them. A transpose swaps the
axes, so row c of the result is column c of the original. Both only write a new description of the same block of
memory (a new shape and new step sizes), and no number is moved or copied, so the time does not depend on the size.
:::

## How to recognise it

Think of the block whenever a result has the right shape and the wrong numbers: somewhere a reshape did what a
transpose should have done. Think of views whenever an array changes that nobody seemed to write to. In an
interview, say both aloud: "this slice is a view, so I copy before I write".

A reshape is the right tool when the numbers are already in the right order and need another cut. It cannot reorder
anything. The next lesson is about the axes that a shape creates, and what it means to sum along one of them.
