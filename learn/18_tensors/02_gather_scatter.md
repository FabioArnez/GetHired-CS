+++
id = "ten2"
title = "Gather and scatter"
minutes = 50
tier = "core"
requires = ["ten1", "arr4", "arr5"]
leads_to = ["pt03", "pt18"]
summary = "Look up a table of picks in one call, send a table of values to their places in another, and choose the axis without guessing."
+++

**After this lesson you can** pick different cells from every row or column of a tensor with one `gather`, add values
into the cells they name with one `scatter_add_`, and say the shape of both results before you run them.

## Start with a guess

`index` below holds column numbers: its first row belongs to the first row of `x`, its second row to the second. Guess
what comes out; a wrong answer is fine.

::: predict
What does this print?

```python
import torch

x = torch.tensor([[10, 20, 30],
                  [40, 50, 60]])
index = torch.tensor([[2, 0],
                      [1, 1]])
print(x.gather(1, index).tolist())
```

Row 0 asks for its columns 2 and 0 and gets 30 and 10. Row 1 asks twice for its column 1 and gets 50 twice. The result has
the shape of `index`, (2, 2), and not that of `x`.
:::

## One pick for every cell of the result

`gather` fills its result cell by cell. For each cell it reads one number of `index` and looks up one number of `x`.
Written as loops, for `out = x.gather(1, index)`:

```python
for i in range(index.shape[0]):
    for j in range(index.shape[1]):
        out[i, j] = x[i, index[i, j]]
```

Three things can be read off that last line:

- **The result has the shape of the index.** One number of `index` makes one number of `out`.
- **The axis you name is the one along which the index replaces the position.** With `dim=1`, the number from `index`
  stands where the column number of `x` belongs.
- **Every other position stays what it is.** Row i of the result reads only in row i of `x`.

With `dim=0` the number from `index` stands in the place of the row, and the column stays:

| call | cell of the result | the numbers in `index` are |
|---|---|---|
| `x.gather(0, index)` | `out[i, j] = x[index[i, j], j]` | row numbers, a separate choice for every column |
| `x.gather(1, index)` | `out[i, j] = x[i, index[i, j]]` | column numbers, a separate choice for every row |

So you choose `dim` with one question: **what do the numbers in `index` count?** If they are column numbers, it is 1.
With three axes the rule is the same: `gather(2, index)` replaces the last of three positions and keeps the first two.

::: hand show=x,index,out
`out = x.gather(0, index)` is worked out by hand. `out` has the shape of `index`, (2, 3). The number for `out[r, c]` comes
from **column c** of `x`, and `index[r, c]` says from which **row** (rows and columns are counted from 0). Click the cells
of `x` that are read, in the order in which `out` is filled: its upper row from left to right, then its lower row. Each
number is written into `out` as you go. You are finished when `out` is full.

```python
import torch

x = torch.tensor([[11, 12, 13],
                  [21, 22, 23],
                  [31, 32, 33],
                  [41, 42, 43]])
index = torch.tensor([[3, 0, 1],
                      [0, 2, 1]])
out = torch.zeros(2, 3, dtype=torch.int64)
for r in range(2):
    for c in range(3):
        out[r, c] = x[index[r, c], c]  #! pick x[index[r, c], c]
```

Every column of `out` was read from the same column of `x`. The 23 was picked twice, and the 31 not at all: a gather
may repeat numbers and leave numbers out.
:::

::: quiz
`price` has shape (50, 8): 50 articles, 8 shops. `offer` has shape (3, 8): for every shop, the numbers of the three
articles that it advertises. Which call gives the prices of the advertised articles, shape (3, 8)?

- [ ] `price.gather(1, offer)` :: This reads the numbers in `offer` as positions along axis 1. What stands on axis 1 of `price`, and what are the numbers in `offer`?
- [x] `price.gather(0, offer)` :: The numbers in `offer` are article numbers, and the articles are axis 0. The shop, axis 1, stays what it is.
- [ ] `price[offer]` :: An index array on its own brings whole rows along. The result has shape (3, 8, 8): each advertised article with the prices of all shops.
- [ ] `price.gather(0, offer.transpose(0, 1))` :: The dim is right. But `offer` now has 8 rows and 3 columns, and its columns must match the shops of `price`.
:::

## What the index must look like

- **As many axes as `x`.** A single number per row, shape (n,), is refused.
- **Whole numbers that exist as positions.** The type should be `int64`, which PyTorch makes of Python integers anyway. A
  float is an error, and so is a number that is too large. A -1 does not mean "the last one" here: it is an error too.
- **No stretching.** An index is never broadcast. Along the axes that you did not name it may be shorter than `x`; then
  only the first rows (or columns) are served, without a message.

**One pick per row** is the most common case, and there the first rule bites: the picks have shape (n,), one axis too
few. Give them an axis of length 1 at the position of `dim`, and remove it afterwards:

```text
x                                 (3, 4)
pick                              (3,)       one column number per row
column = pick.unsqueeze(1)        (3, 1)     a table with one pick in every row
found = x.gather(1, column)       (3, 1)     the shape of the index
found.squeeze(1)                  (3,)
```

`x[torch.arange(3), pick]` from the lesson "Pick, mask and rank" gives the same three numbers. `gather` has the advantage
when a row has several picks, or when `x` has more than two axes.

::: predict
Two lines of output. Watch where the new axis goes.

```python
import torch

x = torch.tensor([[1, 2, 3, 4],
                  [5, 6, 7, 8],
                  [9, 10, 11, 12]])
pick = torch.tensor([3, 0, 1])
print(x.gather(1, pick.unsqueeze(1)).squeeze(1).tolist())
print(x.gather(1, pick.unsqueeze(0)).tolist())
```

The first line takes column 3 of row 0, column 0 of row 1 and column 1 of row 2: `[4, 5, 10]`. With `unsqueeze(0)` the
index has shape (1, 3): a single row with three picks. All three are read from row 0, which gives `[[4, 1, 2]]`. There is
no error, only a shape that gives the mistake away.
:::

## The mirror: `scatter_add_`

In a gather, every cell of the **result** knows where to read. Often it is the other way round: every cell of the
**source** knows where it belongs. Each payment knows its account, each play its round. That is a scatter. For
`out.scatter_add_(1, index, src)`:

```python
for i in range(src.shape[0]):
    for j in range(src.shape[1]):
        out[i, index[i, j]] += src[i, j]
```

The same expression, `[i, index[i, j]]`, now stands on the left. What follows from that:

- **`index` has the shape of `src`**: one address for every value.
- **You make `out` yourself**, usually zeros. Its length along `dim` is the number of places. Nobody can read that number
  off the index, because the last places may stay empty.
- **Several values may go to the same place.** They add up, and none is lost, unlike with `out[rows, index] += src` (see the
  lesson "Sums and means per group"). A place that nobody names keeps what it had.
- `out` is changed in place, as the underscore says, and it must have the same dtype as `src`.

::: hand show=src,index,out
Every number in `src` is added to one cell of `out`, as `out.scatter_add_(1, index, src)` does it. A number from row r
stays in **row r**, and the number at the same place in `index` says into which **column** of `out` it goes (counted from
0). Go through `src` in reading order: the upper row from left to right, then the lower row. For each number click the
cell **of `out`** in which it lands. You are finished after the last number of `src`.

```python
import torch

src = torch.tensor([[5, 2, 4],
                    [1, 3, 6]])
index = torch.tensor([[2, 0, 2],
                      [3, 1, 3]])
out = torch.zeros(2, 4, dtype=torch.int64)
for r in range(2):
    for c in range(3):
        out[r, index[r, c]] += src[r, c]  #! pick out[r, index[r, c]]
```

Two numbers landed in the same cell in each row, and both count: 5 + 4 and 1 + 6. Four cells were never named and still
hold 0.
:::

Mirror does not mean "undo". The trace gathers with an index and then scatters the result back with the same index.

::: trace
Row 0 picks column 2 three times and never picks column 1. Predict what comes back.

```python
import torch

x = torch.tensor([[5, 8, 2],
                  [7, 1, 9]])
index = torch.tensor([[2, 0, 2, 2],
                      [1, 1, 0, 2]])
out = x.gather(1, index)  #? out[0]
back = torch.zeros(2, 3, dtype=torch.int64)
back.scatter_add_(1, index, out)  #? back[0]
same = back == x  #? same[1]
```

Every number came back as often as it had been picked: the 2 three times, which makes 6, the 1 in the lower row twice, and
the 8 not at all. The original returns only where a position was picked exactly once.
:::

The pair will meet you again in training. If a number was picked three times, the loss depends on it in three places, so
the backward pass of a gather is a scatter-add.

::: quiz
A train has 6 coaches with 8 shelves each, and 30 bags in every coach. `shelf` has shape (6, 30) and says on which shelf
of its coach each bag lies. `weight` has the same shape. Which call gives the weight on every shelf?

- [ ] `weight.gather(1, shelf)` :: A result of `gather` has the shape of the index, (6, 30): one number per bag. And who knows the address here, the shelf or the bag?
- [ ] `torch.zeros(6, 30).scatter_add_(1, shelf, weight)` :: The target needs one cell for every place that can be named. How many shelves does a coach have?
- [ ] `torch.zeros(6, 8).scatter_add_(0, shelf, weight)` :: With `dim=0` the numbers in `shelf` replace the coach. They are shelf numbers.
- [x] `torch.zeros(6, 8).scatter_add_(1, shelf, weight)` :: The bags know where they lie, the coach stays the same, and the shelf number replaces the position along axis 1.
:::

## Two neighbours: `topk` and `masked_fill`

**`x.topk(k, dim=1)`** returns two tensors, `.values` and `.indices`: the k largest values of every row, largest first,
and their **positions**. The positions have shape (rows, k), so they fit into a `gather` as they are. With `visitors`
and `takings` of shape (shops, days), this answers "what did every shop take on its two busiest days?":

```python
busiest = visitors.topk(2, dim=1).indices    # (shops, 2): day numbers
money = takings.gather(1, busiest)           # (shops, 2): looked up in another table
```

**`x.masked_fill(mask, value)`** returns a new tensor in which every cell where `mask` is True holds `value`. It is used
to neutralise cells before the next step: a reading that failed becomes 0 before a sum. The mask may be broadcast,
unlike an index.

::: predict
Two nested lists, one per line.

```python
import torch

x = torch.tensor([[4, 9, 7],
                  [8, 1, 6]])
values, where = x.topk(2, dim=1)
print(where.tolist())
print(x.masked_fill(x > 7, 0).tolist())
```

In row 0 the largest number is the 9 at position 1, then the 7 at position 2. In row 1 it is the 8 at position 0, then the 6
at position 2. If you wrote `[[9, 7], [8, 6]]`, those are the values, the first of the two results. `masked_fill`
replaces the 9 and the 8 and keeps the shape: `[[4, 0, 7], [0, 1, 6]]`.
:::

## What it costs

- **`gather`**: one step per cell of the index, whatever the size of `x`. The result is a new tensor, never a view.
- **`scatter_add_`**: one step per cell of the source, plus the zeros you start from.
- **`topk`**: cheaper than sorting every row when k is small. **`masked_fill`**: one step per cell.

What you save is the Python loop:

```python run
import time
import torch

gen = torch.Generator().manual_seed(0)
x = torch.rand(400, 1000, generator=gen)                      # 400 rows
index = torch.randint(0, 1000, (400, 50), generator=gen)      # 50 picks for each

start = time.perf_counter()
out = torch.zeros(400, 50)
for i in range(400):
    for j in range(50):
        out[i, j] = x[i, index[i, j]]
print(f"two loops: {(time.perf_counter() - start) * 1000:.1f} ms")

start = time.perf_counter()
same = x.gather(1, index)
print(f"gather:    {(time.perf_counter() - start) * 1000:.2f} ms")
print(torch.equal(out, same))
```

## Your turn

::: arrange
Two travellers each choose one of three tickets. Print what each of them pays.

```python
import torch
fare = torch.tensor([[4, 9, 7], [5, 8, 6]])
chosen = torch.tensor([2, 0])
column = chosen.unsqueeze(1)
found = fare.gather(1, column)
print(found.squeeze(1).tolist())
```
:::

::: exercise lten03 complete
Every customer has prices of their own and a basket with several places. Look up the price for each place, then add up
the baskets.
:::

::: exercise lten04 write
From a list of plays per player to a table of points per player and round. Not every player has made the same number of
plays, so some places in the list are empty.
:::

::: explain
You are given a tensor of values and a tensor of positions. How do you decide between `gather` and `scatter_add_`, and
where does the shape of the result come from in each case?
---
Ask who knows the address. If every cell of the result knows where to read, it is a gather, and the result has the shape
of the index. If every value of the source knows where it belongs, it is a scatter-add: the index has the shape of the
source, and the result has the shape of the target, which you make yourself because the index does not say how many
places there are.
:::

## How to recognise it

"For every row, the entries given by ..." is a gather: the price of each chosen article, the score of the right answer.
"Every item belongs to ..., add them up" is a scatter-add. Before you write either, say what the numbers in the index count.
That is the `dim`.

If all rows pick the same columns, plain indexing is enough: `x[:, cols]`. If whole axes change places, use the three
steps of the lesson "From arrays to tensors".

In the gym, "gather, scatter_add, masked_fill, topk" (pt03) asks for four small functions built from these calls, and
"Tensor Puzzles II: Masks, Scatter and Buckets" (pt18) takes the calls away and lets you rebuild them from indexing and
products.
