+++
id = "arr3"
title = "Shapes that stretch: broadcasting"
minutes = 50
tier = "core"
requires = ["arr1", "arr2"]
leads_to = ["np01", "np16", "pt17"]
summary = "Say what comes out when two different shapes meet, and compute a result for every pair without a loop."
+++

**After this lesson you can** say which shape comes out when two arrays of different shapes meet, or that they do not
fit, and compute a result for every pair of things without a loop.

## Start with a guess

Three guesses are compared with three true values, and every guess is right. One array has shape (3,), the other
(3, 1). Guess first; a wrong answer is fine.

::: predict
What does this print?

```python
import numpy as np

guess = np.array([1, 2, 3])          # shape (3,)
truth = np.array([[1], [2], [3]])    # shape (3, 1)
error = guess - truth
print(error.shape)
```

Not 3 differences but 9: every guess minus every true value. NumPy raises no error, because this is one of its rules at
work. The rule is very useful when you mean it and a silent bug when you do not.
:::

## The rule: write the shapes under each other from the right

Operations such as `+`, `-`, `<` and `==` work cell by cell, so every cell needs a partner. When both arrays have the
same shape, the partner is the cell in the same place. When the shapes differ, NumPy tries to stretch them until they
agree. This is called **broadcasting**. You have used it already: in `2 * x` a single number is stretched over the
whole array.

Whether two shapes fit, and what comes out, takes four steps:

1. **Align.** Write the two shapes under each other, starting from the **right**.
2. **Fill.** Where one shape has no length left, write a 1.
3. **Compare.** On every axis the two lengths must be equal, or one of them must be 1. Otherwise it is an error.
4. **Stretch.** An axis of length 1 is repeated until it has the other length. That is the length of the result.

```text
x          (2, 3, 4)              x          (2, 3, 4)
y             (3, 1)              z             (2, 4)

y filled   (1, 3, 1)              z filled   (1, 2, 4)
result     (2, 3, 4)              error: 3 against 2
```

Two details decide most cases. The alignment starts at the right, so an array with one axis always meets the **last**
axis of the other. And only a length of exactly 1 stretches: 2 against 4 is an error, although 4 is a multiple of 2.

| `a` | `b` | `b` filled | shape of `a + b` |
|---|---|---|---|
| (2, 3) | (3,) | (1, 3) | (2, 3): the same 3 numbers are added to every row |
| (2, 3) | (2, 1) | (2, 1) | (2, 3): each row gets one number of its own |
| (2, 3) | (2,) | (1, 2) | error: 3 against 2 |
| (3,) | (2, 1) | (2, 1) | (2, 3): both arrays are stretched |

::: trace
`wide` shows what the stretch of `col` looks like. `np.broadcast_to` does that step alone, so that you can see it.

```python
import numpy as np

x = np.array([[1, 2, 3], [4, 5, 6]])
row = np.array([10, 20, 30])
col = np.array([[100], [200]])
a = x + row  #? a[1].tolist()
wide = np.broadcast_to(col, (2, 3))
b = x + col  #? b[1].tolist()
both = row + col  #? both.shape
corner = int(both[1, 0])
```

`row` was used for both rows of `x`, and each number of `col` for one whole row. `wide` shares its memory with `col`:
NumPy did not write any copies, it reads the same number three times. In `row + col` neither array has the shape of
the result.
:::

::: predict
Four lines: a shape or the word `error` for each pair. Write every pair under each other from the right.

```python
import numpy as np

pairs = [((4, 3), (3,)), ((4, 3), (4,)), ((4, 1), (1, 6)), ((2, 1, 5), (3, 5))]
for a, b in pairs:
    try:
        print((np.ones(a) + np.ones(b)).shape)
    except ValueError:
        print("error")
```

(3,) meets the last axis of (4, 3) and fits. (4,) meets that same last axis, 3 against 4, and does not fit: that the
other axis has length 4 does not help. (4, 1) and (1, 6) both stretch, to (4, 6). In the last pair (3, 5) is filled to
(1, 3, 5), so the result is (2, 3, 5).
:::

If you want to check a pair without making arrays: `np.broadcast_shapes((4, 3), (3,))` returns the shape or raises an
error.

## The accident

Now the bug from the start is easy to read:

```text
guess            (3,)     filled (1, 3)
truth          (3, 1)
result         (3, 3)     both are stretched, nobody complains
```

The shapes (n,) and (n, 1) both look like "n numbers", and in practice they come from different places: a model
returns one row per example, shape (n, 1), and a file gives a plain list, shape (n,). The damage shows up later, in a
number that is wrong without looking wrong:

```python run
import numpy as np

guess = np.array([1, 2, 3])
truth = np.array([[1], [2], [3]])
print(np.abs(guess - truth).mean())          # every guess is right, and still this is not 0
print(np.abs(guess - truth[:, 0]).mean())    # both have shape (3,)
```

Two habits protect you. Keep plain vectors as (n,) and make a column only on purpose. And before you subtract two
arrays that should match cell by cell, say so in the code: `assert guess.shape == truth.shape`.

::: quiz
`pred` has shape (64, 1) and `target` has shape (64,). The line `((pred - target) ** 2).mean()` runs without an error.
What does it average?

- [ ] 64 squared differences, one for each example :: That needs two arrays of the same shape. Write (64, 1) and (64,) under each other from the right: what does the 1 meet?
- [x] 4096 squared differences, every prediction against every target :: (64,) is filled to (1, 64). Against (64, 1) both stretch, and the difference has shape (64, 64).
- [ ] 64 squared differences, because NumPy drops an axis of length 1 when it is not needed :: Broadcasting never removes an axis. It can only add axes and stretch those of length 1.
- [ ] The first prediction against all 64 targets :: An axis of length 1 is stretched, but which of the two axes of `pred` has length 1? All 64 predictions are still there.
:::

## `None` makes a new axis

To get the stretch you want, you put an axis of length 1 where it is needed. `None` inside an index does that: it makes
a new axis of length 1 at its own position. (`np.newaxis` is another name for `None`.)

| expression | shape | what it is |
|---|---|---|
| `a` | (3,) | a plain vector |
| `a[:, None]` | (3, 1) | a column: the numbers stand on axis 0 |
| `a[None, :]` | (1, 3) | a row: the numbers stand on axis 1 |
| `x[:, None, :]` with `x` of shape (6, 4) | (6, 1, 4) | the rows of `x` with a free axis between them and their numbers |

No number moves. The result is a view: the same block with another description.

::: quiz
`x` has shape (8, 3), and `w` has shape (8,): one weight for each row of `x`. Which expression multiplies every row by
its own weight and has shape (8, 3)?

- [ ] `x * w` :: (8,) is aligned from the right, so it meets the 3 and not the 8. This raises an error.
- [ ] `x * w[None, :]` :: This writes out what NumPy fills in anyway: (1, 8) against (8, 3). The weights still stand on the last axis.
- [x] `x * w[:, None]` :: (8, 1) against (8, 3): the weights stand on axis 0, one per row, and each is stretched over its 3 numbers.
- [ ] `x.T * w` :: (3, 8) against (8,) fits, and the products are right. But look at the shape of the result.
:::

## Every `a` with every `b`

Here is the use that makes broadcasting worth learning. Three prices, four delivery fees, and you want every total:

```python
for i in range(len(a)):
    for j in range(len(b)):
        total[i, j] = a[i] + b[j]
```

Put `a` on axis 0 and `b` on axis 1, and let both stretch: `total = a[:, None] + b[None, :]`. The shapes (3, 1) and
(1, 4) give (3, 4). Cell `[i, j]` holds `a[i] + b[j]`: **the rows belong to the array that has the `None` second, the
columns to the array that has the `None` first.** The operation can be any other that works cell by cell.

`a[:, None] + b` gives the same, because a missing axis is filled in on the left. Writing `b[None, :]` costs nothing
and shows that you meant it.

```python run
import time
import numpy as np

a = np.arange(600)
b = np.arange(500)
total = np.zeros((600, 500))

start = time.perf_counter()
for i in range(len(a)):
    for j in range(len(b)):
        total[i, j] = a[i] + b[j]
print(f"two loops:    {(time.perf_counter() - start) * 1000:.1f} ms")

start = time.perf_counter()
same = a[:, None] + b[None, :]
print(f"broadcasting: {(time.perf_counter() - start) * 1000:.1f} ms")
print(same.shape, np.array_equal(total, same))
```

A comparison works in the same way and gives an array of True and False. Two such arrays are combined cell by cell with
`&` ("and") or `|` ("or"). Put each comparison in parentheses: `(a[:, None] > 2) & (b[None, :] < 5)`.

::: hand show=a,b,is_two
`is_two` has shape (3, 4) and is going to be `a[:, None] - b[None, :] == 2`. At the start all of its cells are False
(F). Click every cell of `is_two` that has to become True, in reading order: upper rows first, and from left to right
within a row. You are finished when no such cell is left.

```python
import numpy as np

a = np.array([4, 7, 3])
b = np.array([5, 2, 1, 2])
is_two = np.zeros((3, 4), dtype=bool)
for i in range(3):
    for j in range(4):
        if a[i] - b[j] == 2:
            is_two[i, j] = True  #! pick is_two[i, j]
```

The rows belong to `a` and the columns to `b`. In row 0 stand 4 - 5, 4 - 2, 4 - 1 and 4 - 2, so columns 1 and 3 are
True. In row 1 it is 7 - 5, in row 2 it is 3 - 1. With the two `None` swapped the array would have shape (4, 3).
:::

## Every pair of rows

The same idea works when the things to be paired are rows and not single numbers. Two pupils and three answer keys,
four questions each: how many answers agree, for every pupil with every key?

- `sheets` has shape (2, 4) and `keys` has shape (3, 4).
- `sheets[:, None, :]` has shape (2, 1, 4) and `keys[None, :, :]` has shape (1, 3, 4).
- Compared cell by cell, they give (2, 3, 4): pupil, key, question.
- A sum along the last axis removes the questions. What is left is (2, 3): one count for every pair.

::: trace
Say each shape before you step. The sum counts, because True counts as 1.

```python
import numpy as np

sheets = np.array([[1, 2, 2, 3], [4, 2, 1, 3]])
keys = np.array([[1, 2, 2, 2], [4, 4, 1, 3], [3, 2, 1, 1]])
left = sheets[:, None, :]  #? left.shape
right = keys[None, :, :]
same = left == right  #? same.shape
score = same.sum(axis=2)  #? score[0].tolist()
best_key = score.argmax(axis=1)
```

`same[0]` is pupil 0 against all three keys, one key per row. The axis of the questions was there for the comparison
only, and the sum took it away again.
:::

::: predict
Two shapes, one per line.

```python
import numpy as np

x = np.zeros((6, 4))
y = np.zeros((9, 4))
z = x[:, None, :] + y[None, :, :]
print(z.shape)
print(z.max(axis=2).shape)
```

(6, 1, 4) against (1, 9, 4): the first two axes stretch, the last one is equal, so `z` has shape (6, 9, 4). The maximum
along axis 2 removes the 4 and leaves one number for each of the 6 * 9 pairs of rows.
:::

## What it costs

- **The stretching is free.** No copies are written. NumPy reads the same numbers several times.
- **The result is not.** For n and m things it holds n * m numbers, and each of them takes time to compute and memory
  to keep: 8 bytes for a `float64` or an `int64`, 1 byte for a True or False.
- **Every pair of rows costs one axis more.** With 10 000 rows on each side and 100 numbers per row, the array in the
  middle has 10 000 * 10 000 * 100 numbers. That is 80 GB as `float64`, even if the next line reduces it to one number
  per pair, because the large array is built first.

There are two ways out. Handle the rows of one side in portions, say 500 at a time, and reduce each portion before the
next one starts. Or find a formula that reaches the result for all pairs without building the large array. An
interviewer who asks for "every pair" will usually ask for the memory next.

::: quiz
`a` has 20 000 numbers and `b` has 30 000, both `float64` (8 bytes per number). How much memory does the result of
`a[:, None] - b[None, :]` need?

- [ ] About 0.4 MB, as much as `a` and `b` together :: That is what the two inputs need. The result has a cell for every pair.
- [ ] Next to nothing, because stretched arrays are not copied :: The stretched inputs are not copied, that is true. But the differences are new numbers, and they have to be stored somewhere.
- [x] About 4.8 GB :: 20 000 * 30 000 is 600 million cells, at 8 bytes each.
- [ ] About 0.24 MB, the size of the larger input :: The result takes the larger length on **each** of its two axes, so the two lengths are multiplied.
:::

::: note `+=` does not stretch its left side
`x += y` writes into the block of `x`, and a block cannot grow. If `x` has shape (3,) and `y` has shape (2, 3), then
`x + y` works and gives (2, 3), while `x += y` raises an error.
:::

## Your turn

::: arrange
Three children, four games with a minimum age. Print how many games each child may play.

```python
import numpy as np
ages = np.array([7, 12, 18])
minimum = np.array([6, 10, 12, 16])
allowed = ages[:, None] >= minimum[None, :]
games_per_child = allowed.sum(axis=1)
print(games_per_child.tolist())
```
:::

::: exercise larr05 complete
A timetable: the minutes from every departure to every arrival, including trains that arrive after midnight.
:::

::: exercise larr06 write
Which number lies in which interval, for all of them at once, and how many intervals hold each number? Decide on the
two shapes before you write the first line.
:::

::: explain
`x - x.mean(axis=1)` raises an error when `x` has shape (4, 3). When `x` has shape (4, 4) it runs and gives wrong
numbers. Why, and how do you write it so that both cases are right?
---
The four row means have shape (4,), and shapes are aligned from the right, so they meet the last axis. With 3 columns
that is 3 against 4, an error. With 4 columns it fits, and the mean of row j is subtracted from column j. The means have
to stand on axis 0, in shape (4, 1): `x.mean(axis=1, keepdims=True)`, or `x.mean(axis=1)[:, None]`.
:::

## How to recognise it

The signal is the word "every" used twice: every departure with every arrival, each query with each document. In code
it is a double loop whose body uses only `a[i]` and `b[j]`. Give each side an axis of its own, and say the shape of the
result and its memory before you write the line.

It is the wrong tool when each `a` belongs to exactly one `b`. Then the two arrays should have the same shape, and a
stretch is a bug. It does not help either when a cell needs the result of the cell before it, as in a running total.

PyTorch follows the same rule. In the gym, "Pairwise Distances Without Loops" (np01) asks for a result for every pair
of rows without the large array in the middle, "IoU Matrix and Non-Maximum Suppression" (np16) pairs every box with
every box, and "Tensor Puzzles I: Broadcasting Building Blocks" (pt17) builds a small library out of little more than
this rule.
