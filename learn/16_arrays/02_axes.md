+++
id = "arr2"
title = "An axis is a direction"
minutes = 50
tier = "core"
requires = ["arr1"]
leads_to = ["np14", "pt13"]
summary = "Say the shape of a sum, a mean or a maximum before you run it, and line the result up with the original again."
+++

**After this lesson you can** add up, average or search an array along any of its axes, say the shape of the result
before you run the line, and line that result up with the array it came from.

## Start with a guess

The array below has 2 rows and 3 columns, so axis 0 has length 2 and axis 1 has length 3. Which numbers does
`x.sum(axis=0)` add together? Guess first; a wrong answer is fine.

::: predict
What does this print?

```python
import numpy as np

x = np.array([[1, 2, 3],
              [10, 20, 30]])
print(x.sum(axis=0).tolist())
```

The result has three numbers, one for each column: 1 + 10, 2 + 20, 3 + 30. The answer many people expect is
`[6, 60]`, the totals of the two rows. Axis 0 is the axis of the rows, so `axis=0` sounds like "for each row". It
means the opposite: the rows are what gets added together, and they are gone afterwards.
:::

## The axis you name is the one that disappears

An operation that turns many numbers into fewer is called a **reduction**: a sum, a mean, a maximum. Without an
argument, `x.sum()` reduces the whole array to one number. With `axis=` it works along one axis only.

An **axis** is a direction in which you can walk through the array. In an array of shape (2, 3), walking along axis 0
takes you down, from row to row. Walking along axis 1 takes you to the right, from column to column. The reduction
`x.sum(axis=0)` walks along axis 0 and adds up what it meets, once for every column.

```text
               axis 1 →
  axis 0       1    2    3    |    6       x.sum(axis=1), shape (2,)
    ↓         10   20   30    |   60
              ------------
              11   22   33
              x.sum(axis=0), shape (3,)
```

You can work out the shape of any reduction without looking at a single number:

1. **Write** the shape down: (2, 3).
2. **Cross out** the axis that is named: with `axis=0` the 2 goes.
3. **Read** what is left: (3,). Each of these 3 cells was made from the 2 numbers along the axis you crossed out.

| call on `x` of shape (2, 3) | crossed out | shape of the result | each cell is made from |
|---|---|---|---|
| `x.sum(axis=0)` | the 2 | (3,) | 2 numbers, a whole column |
| `x.sum(axis=1)` | the 3 | (2,) | 3 numbers, a whole row |
| `x.sum()` | both | (), a single number | all 6 numbers |

Everyday language names the other axis, and that is where the confusion comes from. "The total **per row**" says that
the rows stay, so it is the columns that must go: `axis=1`. Remember it as one sentence: **"per" names the axis that
stays, `axis=` names the axis that goes.**

::: hand show=x,first,second
`x` has shape (3, 4). Click the cells that are added up into **cell 2 of `x.sum(axis=0)`**. After that, click the
cells that are added up into **cell 1 of `x.sum(axis=1)`**. Positions are counted from 0. Within each of the two sums,
click in reading order: upper rows first, and from left to right within a row. The two sums grow in `first` and
`second` as you click. You are finished when both are complete.

```python
import numpy as np

x = np.array([[1, 2, 3, 4], [5, 6, 7, 8], [9, 0, 1, 2]])
first = 0
second = 0
for r in range(3):
    first = first + int(x[r, 2])  #! pick x[r, 2]
for c in range(4):
    second = second + int(x[1, c])  #! pick x[1, c]
```

`x.sum(axis=0)` has shape (4,): its cell 2 belongs to column 2, and it took one number from every row, 3 + 7 + 1 = 11.
`x.sum(axis=1)` has shape (3,): its cell 1 belongs to row 1, and it took one number from every column, 26 in all.
:::

The rule is the same for every reduction: `sum`, `mean`, `max`, `min`, `std`, and for arrays of True and False also
`any` and `all`. One more thing is worth knowing. In a sum True counts as 1 and False as 0, so the sum of a comparison
is a count.

```python run
import numpy as np

x = np.array([[1, 2, 3], [10, 20, 30]])
print(x.sum(axis=0), x.sum(axis=1), x.sum())
print(x.max(axis=1), x.mean(axis=0))
print((x > 2).sum(axis=1))    # for every row: how many of its numbers are above 2
```

Change an `axis=` and say the new shape before you run the block again.

::: quiz
`scores` has shape (30, 5): 30 students, 5 questions. You want the average score of each student. Which call gives it?

- [ ] `scores.mean(axis=0)`, because the students are axis 0 :: Cross out the axis that is named. With `axis=0` the 30 goes. How many numbers are left, and what does each of them stand for?
- [ ] `scores.mean()`, because every student is in the array :: Without an axis everything is averaged into one single number.
- [ ] `scores.mean(axis=30)`, because there are 30 averages :: `axis=` takes the position of an axis in the shape, not a length. This array has the axes 0 and 1 only, so the call raises an error.
- [x] `scores.mean(axis=1)`, because the questions have to go :: "Per student" says that the 30 stays. Crossing out the 5 leaves (30,).
:::

## Three axes, the same rule

Nothing changes when an array has more axes, and here the rule is worth more than any picture of rows and columns.
Take the sales of 2 shops on 3 days for 4 products, shape (2, 3, 4):

| call | shape of the result | in words |
|---|---|---|
| `x.sum(axis=0)` | (3, 4) | the shops are gone: per day and product |
| `x.sum(axis=1)` | (2, 4) | the days are gone: per shop and product |
| `x.sum(axis=2)` | (2, 3) | the products are gone: per shop and day |
| `x.sum(axis=(1, 2))` | (2,) | days and products are gone: per shop |

- **Several axes at once** are written as a tuple. All of them are crossed out.
- **A negative axis** counts from the end, as an index of a list does. `axis=-1` is the last axis, however many there
  are, so `x.sum(axis=-1)` is `x.sum(axis=2)` here.
- **After a reduction the axes are numbered anew.** `x.sum(axis=1)` has shape (2, 4), and the products, axis 2 before,
  are now axis 1. The tuple saves you from that trap.

::: trace
`x` holds what 2 shops sold on 3 days, 4 products each. Say each shape before you step.

```python
import numpy as np

x = np.array([[[1, 0, 2, 0], [0, 1, 0, 3], [2, 0, 0, 1]],
              [[4, 1, 0, 0], [0, 0, 5, 1], [1, 2, 0, 0]]])
both_shops = x.sum(axis=0)  #? both_shops.shape
one_cell = int(both_shops[0, 0])  #? one_cell
all_days = x.sum(axis=1)
per_shop = x.sum(axis=(1, 2))  #? per_shop
in_two_steps = all_days.sum(axis=1)
```

`both_shops[0, 0]` is `x[0, 0, 0] + x[1, 0, 0]`: the same day and the same product, one number from each shop.
`in_two_steps` agrees with `per_shop`. Its second step says `axis=1` and means the products, because the days were
already gone.
:::

::: predict
Three lines of output, one shape each. Write the shape down and cross out.

```python
import numpy as np

x = np.zeros((5, 2, 7))
print(x.sum(axis=1).shape)
print(x.max(axis=(0, 2)).shape)
print(x.mean(axis=-1).shape)
```

Crossing out axis 1 leaves (5, 7). Crossing out the first and the last axis leaves (2,), a tuple with one length. The
last axis is the 7, so the mean along `-1` has shape (5, 2).
:::

## `argmax`: where, not how much

`x.max(axis=1)` gives the largest value of every row. `x.argmax(axis=1)` gives its **position**: how far you have to
walk along the named axis to meet it. The shape follows the same rule. If the largest value occurs twice, the first
position wins. `argmin` does the same for the smallest value.

Without an axis, `x.argmax()` gives one position in the whole block, counted rows first.

::: predict
Two lists of positions, one per line.

```python
import numpy as np

x = np.array([[3, 9, 9],
              [7, 1, 5]])
print(x.argmax(axis=1).tolist())
print(x.argmax(axis=0).tolist())
```

With `axis=1` there is one answer per row, a column number: 9 is found first at column 1, and 7 stands at column 0.
With `axis=0` there is one answer per column, a row number: 7 beats 3 in row 1, then 9 wins twice in row 0. If you
wrote 9 and 7, you gave the values, which is what `max` returns.
:::

## `keepdims=True`: the axis stays, with length 1

Often the result goes straight back to the array it came from. How far is every number behind the largest one of its
own row? You need `x`, shape (2, 3), and the largest number of each row, shape (2,). The two do not line up: in (2,)
nothing says any more that these numbers belong to rows and not to columns.

With `keepdims=True` the reduced axis is not removed. It stays, with length 1, and the result has shape (2, 1): one
number per row, standing in a column beside the rows. In `best - x` the one number of a row is then used for all three
numbers of that row. (How such a stretch works in general is the subject of the lesson "Shapes that stretch:
broadcasting".)

::: trace
Compare the drawings of `flat` and `best`. They hold the same two numbers.

```python
import numpy as np

x = np.array([[7, 9, 4], [20, 50, 30]])
flat = x.max(axis=1)
try:
    behind = flat - x
except ValueError:
    fits = False
best = x.max(axis=1, keepdims=True)  #? best.shape
behind = best - x  #? behind[1].tolist()
furthest = behind.argmax(axis=1)  #? furthest
```

`flat` has shape (2,) and does not fit (2, 3). `best` has shape (2, 1) and does: 9 is used for the first row, 50 for
the second. The last line reduces again, and this time the axis may disappear, because nothing has to line up any more.
:::

An array with as many rows as columns is the dangerous case. For a shape of (3, 3), `x.max(axis=1) - x` raises no
error: it subtracts column 0 from the maximum of row 0, column 1 from the maximum of row 1, and so on, which is
nonsense. So write `keepdims=True` whenever a result goes back against its own array, whether or not an error tells you
to.

::: quiz
`x` has shape (5, 3). What does `x.max(axis=1, keepdims=True) - x` do that `x.max(axis=1) - x` does not?

- [ ] Nothing: `keepdims` only changes how the result is printed :: It changes the shape, (5, 1) and not (5,). Does (5,) line up with (5, 3)?
- [x] It compares every number with the maximum of its own row :: The maxima have shape (5, 1), one per row, and each is used for the 3 numbers of its row. Without `keepdims` the shape is (5,), which does not fit (5, 3), and the line raises an error.
- [ ] It compares every number with the maximum of its own column :: `axis=1` crosses out the columns, so there are 5 maxima, one per row. `keepdims` does not change which numbers are compared.
- [ ] It avoids a copy, so it is faster :: Both versions compute the same 5 maxima and need new memory for them. The difference is in the shape.
:::

## Joining arrays: a longer axis or a new one

A reduction takes an axis away. Joining arrays goes the other way, and there are two ways to do it:

- `np.concatenate([a, b, c], axis=k)` joins along an axis that **exists**. That axis grows. The number of axes stays.
- `np.stack([a, b, c], axis=k)` makes a **new** axis at position k. Its length is the number of arrays, and all of
  them must have the same shape.

For three arrays of shape (2, 5):

| | `axis=0` | `axis=1` | `axis=2` |
|---|---|---|---|
| `np.concatenate` | (6, 5) | (2, 15) | an error, there is no axis 2 |
| `np.stack` | (3, 2, 5) | (2, 3, 5) | (2, 5, 3) |

Ask what the pieces are. More rows for the same table: concatenate. Separate things of the same shape, such as one
table per day: stack, and the new axis says which one. The mean over the days is then a reduction along that new axis.

::: predict
Two shapes, one per line.

```python
import numpy as np

a = np.zeros((3, 4))
b = np.zeros((3, 4))
print(np.concatenate([a, b], axis=1).shape)
print(np.stack([a, b], axis=1).shape)
```

`concatenate` makes axis 1 longer, from 4 to 8, and there are still two axes: (3, 8). `stack` puts a new axis of
length 2 at position 1, so the old lengths 3 and 4 stand around it: (3, 2, 4).
:::

## What it costs

- **A reduction** reads every number once: O(n) time for n numbers, whichever axis you name. The only new memory is
  the result.
- **`concatenate` and `stack`** make a new array and copy every number into it: O(n) time and memory for n numbers in
  all. So do not join inside a loop, where every round copies everything collected so far. Append the pieces to a
  Python list and join them once, after the loop.

::: note Coming from R or Matlab
R's `apply(x, 1, sum)` names the axis that **stays**, the opposite of NumPy. Matlab's `sum(x, 1)` names the one that is
added up, as NumPy does, but it counts axes from 1 and always keeps the axis with length 1.
:::

## Your turn

::: arrange
Three days of sales, each a table with one row per shop and one column per product. Print the total of each shop over
all days and products.

```python
import numpy as np
monday = np.array([[3, 1, 4, 0], [1, 5, 0, 9]])
tuesday = np.array([[2, 0, 5, 1], [3, 1, 1, 0]])
wednesday = np.array([[0, 2, 1, 1], [4, 0, 0, 3]])
days = np.stack([monday, tuesday, wednesday])
per_shop = days.sum(axis=(0, 2))
print(per_shop.tolist())
```
:::

::: exercise larr03 complete
Votes per district and party. Turn them into shares of each district's own total, and name the winner of every
district.
:::

::: exercise larr04 write
Rows measured on different scales are brought to the same one: the smallest number of a row becomes 0, the largest 1.
Watch out for a row in which all numbers are equal.
:::

::: explain
A colleague says: "Axis 0 is the rows, so `x.mean(axis=0)` is the mean of each row." What is wrong with that, and how
do you find the shape of the result for any axis?
---
Axis 0 is indeed the axis that runs over the rows, but `axis=` names the axis that is averaged away. The rows are
combined, and one mean per column is left. To find the shape, write down the shape of `x` and cross out the named
axis: (rows, columns) without the first length is (columns,). With `keepdims=True` the crossed-out length becomes 1.
:::

## How to recognise it

Look for the words "per", "for each" and "of its own". The thing they name stays; every other axis goes into `axis=`.
If the result is then used against the same array ("of its **own** total"), add `keepdims=True`.

Some functions take an `axis=` and remove nothing, because they return as many numbers as they receive: a running
total (`np.cumsum(x, axis=1)`) or sorting (`np.sort(x, axis=1)`). There the axis is only the direction. And a
reduction cannot help when the numbers to be combined do not lie along an axis, for example "the mean per customer" in
a long list of purchases by many customers. That needs labels: see the lesson "Sums and means per group".

PyTorch follows the same rule and writes `dim=` and `keepdim=`. The gym exercises "Batch Norm Forward and Backward"
(np14) and "Normalisation Layers: LayerNorm, RMSNorm, BatchNorm1d" (pt13) turn on this question: along which axes are
the statistics computed, and so which axes disappear?
