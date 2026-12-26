+++
id = "arr4"
title = "Pick, mask and rank"
minutes = 50
tier = "core"
requires = ["arr1", "arr2", "arr3"]
leads_to = ["np04", "np11"]
summary = "Select cells by a condition or by position, say the shape you get, and tell an order from a rank."
+++

**After this lesson you can** select from an array by a condition or by a list of positions, say the shape of the
result before you run the line, and find the largest values, their positions and their ranks without mixing them up.

## Start with a guess

`x > 4` compares every cell of `x` with 4 and gives an array of `True` and `False`. Used as an index, it keeps the
cells where it is `True`. Guess what comes out; a wrong answer is fine.

::: predict
What does this print?

```python
import numpy as np

x = np.array([[5, 1, 7], [2, 8, 3]])
print(x[x > 4].tolist())
```

Row 0 keeps two cells and row 1 keeps one, so the result cannot be a grid: its rows would have different lengths.
NumPy gives **one axis** with the kept cells in reading order, row by row. The information about which row a number
came from is gone.
:::

There are three ways to select: with a condition, with positions, and with one position per row. They differ in the
shape that comes out, so that is what to learn first.

## A mask: keep the cells where a condition holds

An array of booleans with the shape of `x` is called a **mask**. For `x` of shape (2, 3):

- `mask = x > 4` has shape (2, 3), one answer per cell.
- `mask.sum()` counts the `True` cells, because `True` counts as 1. `mask.sum(axis=1)` counts them per row.
- `x[mask]` has one axis, as long as that count.
- `x[mask] = 0` writes into those cells of `x` itself.

A mask may also have **one answer per row**. Then it keeps or drops whole rows, and the columns survive:
`x[x[:, 0] > 2]` asks each row about its first number, and gives an array of shape (rows kept, 3).

Combine conditions with `&` (and), `|` (or) and `~` (not), each condition in parentheses:
`(x > 2) & (x < 8)`. The words `and` and `or` raise an error here, because they want one answer and a mask holds many.

**`np.where(cond, a, b)` is an `if` for every cell.** Where `cond` is true the result takes the cell from `a`,
elsewhere from `b`. It always gives a new array and leaves its inputs alone. The three inputs are stretched to one
shape, as in the lesson "Shapes that stretch: broadcasting", so `a` and `b` may be single numbers, or one number per
column.

::: trace table=x shade=x[mask]
The cells where `mask` is true are filled. Watch which steps make a new array and which one writes into `x`.

```python
import numpy as np

x = np.array([[3, 9, 4, 6], [8, 2, 7, 5]])
mask = x > 5
count = int(mask.sum())
big = x[mask]  #? big
capped = np.where(mask, 5, x)  #? capped[0]
x[mask] = 0
still = int(big[0])  #? still
```

`big` has one axis with `count` numbers, `capped` has the shape of `x`. The write through the mask changed `x` and
nothing else: `big` and `capped` have memory of their own.
:::

## Positions: the result has the shape of the index

The second way is to say **where**. The index is an array of whole numbers, and every one of them is replaced by the
number of `x` that stands at that position. So the result has the shape of the index, whatever the length of `x`. A
position may occur several times, or not at all.

::: predict
`price` holds the price of four articles. Each row of `basket` is a customer, each cell the number of an article.

```python
import numpy as np

price = np.array([5, 8, 2, 9])
basket = np.array([[3, 0], [2, 2], [1, 0]])
print(price[basket].tolist())
```

`basket` has shape (3, 2), so the result has shape (3, 2) as well: every article number has been replaced by its
price. Think of `price` as a table in which things are looked up.
:::

If `x` has two axes and you give one array of positions, the positions name **rows**, and each brings its whole row
along: with `x` of shape (4, 3) and `idx` of shape (5,), `x[idx]` has shape (5, 3).

## One pick per row

The third way comes up most in numerical code: every row picks one cell, each from a column of its own. Try it by
hand first.

::: hand show=scores,choice,picked
Each row of `scores` picks one cell. The number in `choice` at position r is the **column** that row r picks (rows and
columns are counted from 0). Click the picked cells in `scores`, from the top row to the bottom row. Each picked number
is then written into `picked`. You have finished when every row has picked once.

```python
import numpy as np

scores = np.array([[12, 15, 11], [24, 20, 27], [33, 38, 36], [41, 46, 45]])
choice = np.array([2, 0, 0, 1])
picked = np.zeros(4, dtype=int)
for r in range(4):
    picked[r] = scores[r, choice[r]]  #! pick scores[r, choice[r]]
```

Four rows gave four numbers. The cell in row r is found by two positions together: r itself and `choice[r]`.
:::

In code, give one index array per axis. NumPy walks through them **in pairs**: the first row with the first column, the
second row with the second column, and so on.

```text
rows          0    1    2    3        np.arange(4), "every row once"
choice        2    0    0    1        one column for each row
              |    |    |    |
cells       0,2  1,0  2,0  3,1        scores[np.arange(4), choice]   shape (4,)
```

The wrong version looks shorter: `scores[:, choice]`. The colon means "all rows", so nothing is paired. Every row is read
at all four columns, and the result has shape (4, 4). The numbers you wanted stand on its diagonal, hidden among
twelve others. An average over it raises no error and is wrong.

::: quiz
`scores` has shape (3, 5): three questions with five options each. `right = np.array([4, 0, 2])` holds the number of the
correct option for each question. Which expression gives the three scores of the correct options?

- [ ] `scores[:, right]` :: The colon takes all rows for every number in `right`. What shape does that give?
- [ ] `scores[right]` :: One index array on its own names rows. Here it asks for rows 4, 0 and 2 of an array with three rows.
- [ ] `scores[right, np.arange(3)]` :: The pairs are (row, column) in that order. Which axis of `scores` holds the questions?
- [x] `scores[np.arange(3), right]` :: Two index arrays of length 3 are read in pairs: cells (0, 4), (1, 0) and (2, 2). The result has shape (3,).
:::

**Several picks per row, or per column.** `np.take_along_axis(x, idx, axis)` does the same kind of lookup when `idx` has
as many axes as `x`. The numbers in `idx` replace the position along `axis`, and the other position stays what it
is. With `axis=0`, cell [r, c] of the result is `x[idx[r, c], c]`: every column does its own picking. With `axis=1`,
every row does.

Its usual partner is `np.argsort`, which the next section explains: it gives the positions that put numbers in order.
Run this, and compare the last shape with the others.

```python run
import numpy as np

x = np.array([[30, 1], [10, 3], [20, 2]])              # (3, 2)
order = np.argsort(x, axis=0)                          # (3, 2): an order for each column
print(order.tolist())
print(np.take_along_axis(x, order, axis=0).tolist())   # (3, 2): each column sorted by itself
print(x[order].shape)                                  # every number in `order` brought a whole row
```

## Order: positions, not values

`np.sort(x)` gives the values in rising order. `np.argsort(x)` gives the **positions** of those values: first the
position of the smallest, then of the second smallest, and so on. Hence `x[np.argsort(x)]` is the sorted array. You
need the positions whenever something else has to be put in the same order, such as names that belong to the
values.

::: predict
Write the positions 0, 1, 2 under the numbers first.

```python
import numpy as np

x = np.array([7, 2, 5])
print(np.argsort(x).tolist())
```

The smallest number is 2, at position 1. Then comes 5 at position 2, then 7 at position 0. The likely wrong answer is
`[2, 0, 1]`, which says for each number how many are smaller. That is its rank, and the next lines are about the
difference.
:::

For the largest first, sort the negated numbers: `np.argsort(-x)`. If equal numbers must keep the order in which they
stand in `x`, write `kind="stable"`; the default does not promise it.

## The rank is another question

The **order** answers "who is in place 0, 1, 2, ...?". The **rank** answers "in which place is number 0, number 1,
...?". Both are lists of whole numbers from 0 to n - 1, which is why they are so often confused. By hand, with the
smallest in place 0:

| | position 0 | position 1 | position 2 | position 3 |
|---|---|---|---|---|
| `x` | 20 | 40 | 10 | 30 |
| `order` | 2 | 0 | 3 | 1 |
| `rank` | 1 | 3 | 0 | 2 |

Read `order` as "place 0 goes to position 2, place 1 to position 0, ...". Read `rank` as "the 20 is in place 1, the
40 in place 3, ...". Each can be worked out from the other: if place 2 goes to position 3, then position 3 has rank 2.

The trace does this for four scores, with the **highest** score in place 0. The value -1 stands for "not known yet".

::: trace table=order,rank
Follow one round of the loop: read who is in place r, then write r at that position.

```python
import numpy as np

score = np.array([40, 90, 10, 70])
order = np.argsort(-score)  #? order
rank = np.full(4, -1)
for r in range(4):
    who = order[r]
    rank[who] = r  #? rank
```

The cells of `rank` were filled in the order in which `order` names them, not from left to right. The score of 40 stands
at position 0 and has rank 2, although `order` starts with a 1.
:::

::: quiz
Five runners, numbered from 0, finished in the times `t = np.array([31, 28, 40, 25, 35])`. `np.argsort(t)` gives
`[3, 1, 0, 4, 2]`. What does the 0 in the middle say?

- [ ] Runner 2 came first :: That reads the array as ranks, one per runner. Runner 2 needed 40, the longest time of all.
- [x] Runner 0 came third :: The entries are runners, listed from fastest to slowest. The middle entry is the third place.
- [ ] Runner 0 came first :: The first place is the first entry, and that is a 3: runner 3 with 25.
:::

If all you need is the rank of **one** value, you need no order at all: count the values that are better. That is a
comparison and a sum.

## Only the k largest

Sorting a million numbers to find the best ten does far too much work. `np.argpartition(x, k - 1)` does less. It
arranges the positions so that the k smallest values come first and all others after them, and promises nothing about
the order **inside** the two parts. For the k largest, negate: `np.argpartition(-x, k - 1)[:k]`. The number is k - 1
because places are counted from 0: the value in place k - 1 is the last one that belongs to the group.

```python run
import time
import numpy as np

x = np.random.default_rng(0).random(1_000_000)
k = 10

start = time.perf_counter()
by_sorting = np.argsort(-x)[:k]
print(f"argsort:      {(time.perf_counter() - start) * 1000:.1f} ms")

start = time.perf_counter()
by_parts = np.argpartition(-x, k - 1)[:k]
print(f"argpartition: {(time.perf_counter() - start) * 1000:.1f} ms")

print(sorted(by_sorting.tolist()) == sorted(by_parts.tolist()))   # the same ten positions?
print(x[by_sorting].round(6).tolist())                            # falling
print(x[by_parts].round(6).tolist())                              # the same numbers, not in order
```

If the ten must come out in order, sort those ten afterwards: they are few, so it costs next to nothing.

::: quiz
`x` holds a million different numbers. What is in `top` after `top = np.argpartition(-x, 9)[:10]`?

- [ ] The ten largest numbers, largest first :: Two things to check: what do functions whose name starts with `arg` return, and what does a partition promise about order?
- [ ] The positions of the ten largest numbers, largest first :: They are the right positions. But a partition only separates the ten from the rest.
- [x] The positions of the ten largest numbers, in no promised order :: The minus sign turns "smallest" into "largest", and the ten best stand before all others. Sort those ten if the order matters.
- [ ] The positions of the ten smallest numbers, in no promised order :: Without the minus sign that would be right. The smallest number of `-x` belongs to which number of `x`?
:::

## What it costs

- **A mask, `np.where`, an index array**: one step per cell of the mask or of the index, and a new array for the
  result, never a view. The assignments `x[mask] = 0` and `x[idx] = 0` do write into `x`.
- **`argsort`** of n numbers: O(n log n). Along an axis, each row or column is sorted by itself.
- **`argpartition`**: O(n), whatever k is. Sorting the k found adds O(k log k).

## Your turn

::: arrange
Four shops sell the same book. Print the names of the two cheapest shops, the cheapest first.

```python
import numpy as np
price = np.array([40, 15, 60, 25])
shop = np.array(["Ash", "Birch", "Cedar", "Oak"])
order = np.argsort(price)
cheapest = order[:2]
print(shop[cheapest].tolist())
```
:::

::: exercise larr07 complete
Sensors sometimes report nonsense, and every sensor has its own idea of what is possible. Fill in the two missing
steps: a mask of the bad cells, then an `if` for every cell.
:::

::: exercise larr08 write
Every question of a test has one correct option. Find out how many options a model preferred to it, for all questions
at once.
:::

::: explain
A colleague needs the place of every athlete in a race and returns `np.argsort(times)`. For some races the result is
even right. What does the array really contain, and what should it have contained?
---
`argsort` lists athletes by place: entry 0 is the number of the fastest athlete. The colleague needs the ranks, places
listed by athlete: entry 0 is the place of athlete 0. The two agree only for special orders, for example when the
athletes are already sorted, so a small test can miss the mistake.
:::

## How to recognise it

"All values that ..." is a mask, and the result has one axis. "Replace ... where ..." is `np.where`, and the shape stays.
"For every row, the entry given by ..." is one pick per row: the score of the true class, the price of the chosen offer.
"The best k" is a partition, followed by a small sort if the order matters. "How good is this one compared with the
others?" is a rank. Before you run a selection, say the shape: count of `True`, shape of the index, or number of rows.

These tools do not help when many items must be **added up** in the cell they point to: that needs more care, and is
the subject of the next lesson. In the gym this lesson leads to "Indexing Drills: Gather, Top-k, Ranks" (np04), where you
write these tools for whole tables, and to the "k-Nearest-Neighbours Classifier" (np11), which needs the k smallest
distances of every row.
