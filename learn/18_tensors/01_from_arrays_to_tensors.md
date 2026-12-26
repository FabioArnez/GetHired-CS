+++
id = "ten1"
title = "From arrays to tensors"
minutes = 50
tier = "core"
requires = ["arr1", "arr2"]
leads_to = ["pt01", "pt02"]
summary = "Carry NumPy habits over to PyTorch, know when a new shape costs a copy, and rearrange axes without scrambling the numbers."
+++

**After this lesson you can** move numbers between NumPy and PyTorch without surprises, say when a change of shape
needs a copy, and rearrange the axes of a tensor so that every number lands where you want it.

## Start with a guess

A **tensor** is PyTorch's array. There are two common ways to make one from a NumPy array, and they differ in one
respect. Guess first; a wrong answer is fine.

::: predict
What are the two lines?

```python
import numpy as np
import torch

n = np.array([1, 2, 3])
a = torch.from_numpy(n)
b = torch.tensor(n)
n[0] = 50
print(a[0].item())
print(b[0].item())
```

`torch.from_numpy` makes a tensor that uses the memory of the array, so the write into `n` shows in `a`: 50.
`torch.tensor` always copies what it is given, so `b` still starts with 1. (`.item()` turns a tensor with one element
into a Python number.)
:::

## What carries over, and what does not

Nearly everything you know about arrays holds for tensors. A tensor is one block of numbers of one type with a shape
that says how to read it, rows first. A slice is a view, a sum removes the axis you name, and two shapes are lined up
from the right. If one of these is new to you, read the lessons "One block of numbers and a shape", "An axis is a
direction" and "Shapes that stretch: broadcasting" first.

The differences fit in a table:

| | NumPy | PyTorch |
|---|---|---|
| naming an axis | `x.sum(axis=1, keepdims=True)` | `x.sum(dim=1, keepdim=True)` |
| type made from Python floats | `float64` | `float32` |
| largest value along an axis | `x.max(axis=1)` gives the values | `x.max(dim=1)` gives the values **and** their positions |
| number of elements | `x.size` | `x.numel()`, while `x.size()` is the shape |
| a copy of your own | `x.copy()` | `x.clone()` |
| changing `x` in place | `x += 1` | `x += 1` or `x.add_(1)` |

**The trailing underscore** means "in place". `x.add(1)` returns a new tensor and leaves `x` alone. `x.add_(1)` writes
into the memory of `x`, and so into every view of it and into a NumPy array that shares it.

**Types.** Models compute in `float32`: half the memory of `float64`, and about 7 digits. A tensor made from a NumPy
array keeps the type of the array, which is usually `float64`. Convert once, where the data come in: `x.float()`. Whole
numbers are `int64` in both libraries, and that is the type PyTorch wants for positions and class labels.

**Devices.** The numbers of a tensor lie on a **device**: in main memory (`"cpu"`) or in the memory of a graphics card
(`"cuda"`). `x.to("cuda")` returns a copy on the card; `x` itself stays where it was. All tensors in one operation must
be on the same device, otherwise you get an error. (Plain Python numbers fit everywhere.) So a function that needs a new
tensor makes it where its input lives: `torch.zeros(3, device=x.device)`. NumPy knows main memory only, so the way back is
`x.cpu().numpy()`.

::: quiz
`w = torch.zeros(3)` and `x = torch.tensor(np.array([0.5, 1.5, 2.5]))`. The product `w @ x` raises an error: "expected
both vectors to have same dtype". What is the cause?

- [ ] `w` holds whole numbers, because it was made of zeros :: `torch.zeros` makes floats, as `np.zeros` does. Floats come in more than one size.
- [ ] `torch.tensor` makes `float32`, and `w` is `float64` :: `float32` is what Python floats become. This input already had a type when it arrived.
- [x] `x` kept the `float64` of the NumPy array, and `w` is `float32` :: PyTorch does not convert silently in a matrix product. `x.float()` makes the two agree.
- [ ] A tensor that comes from NumPy cannot be multiplied with one made by PyTorch :: Where a tensor comes from leaves no trace. Look at what the message compares.
:::

## `view`, `reshape` and the order in memory

`x.view(...)` gives the same block a new shape and **never copies**. If that is impossible it raises an error.
`x.reshape(...)` does the same when it can, and copies when it must. To see when it must, look at the **strides**: one
number per axis that says how far a step along this axis jumps in the block.

```text
x = torch.arange(24).view(2, 3, 4)

                      shape        strides
x                     (2, 3, 4)    (12, 4, 1)     a step along axis 0 jumps over 3 * 4 numbers
x.transpose(0, 2)     (4, 3, 2)    (1, 4, 12)     axes 0 and 2 have changed places
x.permute(1, 2, 0)    (3, 4, 2)    (4, 1, 12)     old axis 1 first, then old axis 2, then old 0
```

`transpose` swaps two axes, and `permute` lists the old axes in their new order. Both only write new labels: lengths and
strides change places, and **no number moves**.

A tensor is **contiguous** when reading it rows first walks through the block without a jump, as in the first line. In
the other two lines the reading order and the order in memory no longer agree. `x.contiguous()` returns a tensor
with the numbers written out in reading order, or `x` itself if they already are.

Now both directions of a change of shape are easy to judge:

- **Splitting** one axis into two always works with `view`. The strides of the two parts follow from the old one.
- **Merging** two neighbouring axes works with `view` only if one step along the left axis jumps as far as a whole walk
  along the right one. In `x`, axes 1 and 2 pass: 4 is 4 times 1. In the permuted tensor the last two do not: a step along
  the left one jumps 1, a walk along the right one 2 times 12.

::: quiz
`x = torch.zeros(4, 6, 5)` and `y = x.transpose(0, 1)`, so `y` has shape (6, 4, 5). Which call raises an error?

- [ ] `y.view(6, 2, 2, 5)` :: This splits the axis of length 4 into two. Does cutting an axis into parts ever need the numbers to move?
- [x] `y.view(6, 20)` :: This merges the 4 and the 5. A step along the 4 jumps over 30 numbers in the block of `x`, a walk along the 5 covers only 5. No single stride does both, and `view` does not copy.
- [ ] `y.view(3, 2, 4, 5)` :: Only the 6 is cut, into 3 and 2. The other axes keep their strides.
- [ ] None of them: 120 numbers fit into each of these shapes :: The count is right in all of them. `view` also needs the order in memory to fit.
:::

With `y.reshape(6, 20)` you get the result, at the price of a copy. The difference is easy to measure:

```python run
import time
import torch

x = torch.rand(3000, 4000)

def ms(f):
    start = time.perf_counter()
    f()
    return (time.perf_counter() - start) * 1000

moved = x.view(3000, 40, 100).permute(1, 2, 0)    # (40, 100, 3000)
print(f"view and permute: {ms(lambda: x.view(3000, 40, 100).permute(1, 2, 0)):.3f} ms")
print(f"reshape after it: {ms(lambda: moved.reshape(40, 300000)):.3f} ms")
print(f"reshape of x:     {ms(lambda: x.reshape(1000, 12000)):.3f} ms")   # in order: no copy
```

Whether `reshape` copies depends on the strides, so never use it to get a copy. Say `clone()` when you want one.

## Axes of length 1, and `flatten`

- `x.unsqueeze(k)` puts a new axis of length 1 at position k, like `None` in an index.
- `x.squeeze(k)` removes axis k if its length is 1, and does nothing otherwise. Always name the axis: `x.squeeze()`
  removes **every** axis of length 1, also that of a batch that happens to hold a single example.
- `x.flatten(k)` merges axis k and all axes after it into one.

::: predict
Four shapes, one per line.

```python
import torch

x = torch.zeros(5, 3)
print(tuple(x.unsqueeze(1).shape))
print(tuple(x.unsqueeze(-1).shape))
print(tuple(torch.zeros(1, 7, 1).squeeze(-1).shape))
print(tuple(torch.zeros(2, 3, 4).flatten(1).shape))
```

The new axis goes to position 1, between the two lengths: (5, 1, 3). With -1 it becomes the last one: (5, 3, 1).
`squeeze(-1)` removes the last axis only, so the 1 in front stays: (1, 7). `flatten(1)` keeps axis 0 and merges the
rest, 3 times 4: (2, 12).
:::

## Rearranging: split, move, merge

Three weather stations measure the temperature every morning and every evening, for four days. The data arrive with one
row per station, shape (3, 8). Wanted is a table with one row per day, shape (4, 6): first the morning temperatures of
all stations, then the evening temperatures of all stations.

`x.reshape(4, 6)` has the right shape and is wrong. Its first row holds the first six numbers of the first station,
which are three days of one place. Find the right numbers by hand first.

::: hand show=x,row labels=x[station,time]
Each row of `x` holds the temperatures of one station (A, B, C). The name above a column says which day and whether it was
morning or evening: `2m` is the morning of day 2, `2e` its evening. In a new table, every day gets one row: first the
morning temperatures of stations A, B, C in this order, then the evening temperatures of A, B, C. Click the cells of `x`
that make up the row of **day 3**, in the order in which they will stand there. The row grows in `row`. You are finished
when it is complete.

```python
import torch

station = ["A", "B", "C"]
time = ["1m", "1e", "2m", "2e", "3m", "3e", "4m", "4e"]
x = torch.tensor([[11, 19, 12, 21, 14, 23, 13, 20],
                  [5, 9, 6, 10, 8, 15, 7, 16],
                  [22, 30, 24, 31, 26, 33, 25, 32]])
row = []
day = 2
for part in range(2):
    for s in range(3):
        row.append(x[s, 2 * day + part].item())  #! pick x[s, 2 * day + part]
```

The station changed with every click, the time of day only once. In the block of `x` it is the other way round: there
the station changes slowest of all.
:::

The code does this in three steps, and the same three steps do every rearrangement:

1. **Split** (`view`): give every meaning an axis of its own. The 8 columns are really 4 days with 2 readings each, so
   (3, 8) becomes (3, 4, 2): station, day, reading. What changes fastest in the block goes last.
2. **Move** (`permute`): put the axes in the order in which they should vary in the result, the slowest first. Day by day,
   then morning before evening, then station by station: day, reading, station. Those are the old axes 1, 2, 0, and the
   shape is (4, 2, 3).
3. **Merge** (`reshape`): join neighbours, here reading and station, to (4, 6).

The rule to remember is about step 3. **Two axes can be merged only when they stand next to each other, the slow one on
the left, the fast one on the right.** Everything before it serves to make that true.

::: trace
Every number says where it comes from: 231 is station 2, day 3, reading 1, all counted from 1. `other` merges the same
axes in another order.

```python
import torch

x = torch.tensor([[111, 112, 121, 122, 131, 132, 141, 142],
                  [211, 212, 221, 222, 231, 232, 241, 242],
                  [311, 312, 321, 322, 331, 332, 341, 342]])
split = x.view(3, 4, 2)
moved = split.permute(1, 2, 0)  #? moved.shape
days = moved.reshape(4, 6)  #? days[0]
swapped = split.permute(1, 0, 2)
other = swapped.reshape(4, 6)  #? other[0]
wrong = x.reshape(4, 6)
```

`days`, `other` and `wrong` all have shape (4, 6). In `days` the stations vary fastest, in `other` the readings do, and
the rows of `wrong` do not even belong to one day. No error tells the three apart.
:::

Because a wrong order raises no error, test a rearrangement with numbers that say where they come from, as in the
trace, or compare it with a loop on a small input.

::: quiz
`x` has shape (30, 8): one row per round of a game, one column per player. The 30 rounds belong to 3 sets of 10. You want
shape (3, 80), one row per set: first all 10 rounds of player 0, then all rounds of player 1, and so on. Which
expression is right?

- [ ] `x.reshape(3, 80)` :: Each row does hold one set. But which number comes second in it: the next round of player 0, or the next player?
- [ ] `x.view(3, 8, 10).reshape(3, 80)` :: Neither call moves anything. Naming the lengths 8 and 10 in the wanted order does not put the numbers in that order.
- [x] `x.view(3, 10, 8).permute(0, 2, 1).reshape(3, 80)` :: Split into (set, round, player), as the numbers lie. Move to (set, player, round). Then player is slow, round is fast, and the two can be merged.
- [ ] `x.view(10, 3, 8).permute(1, 2, 0).reshape(3, 80)` :: The move fits the names (round, set, player). But that split puts rounds 0, 1 and 2 into three different sets. Which changes faster from row to row of `x`, the round or the set?
:::

## What it costs

- **`view`, `transpose`, `permute`, `unsqueeze`, `squeeze`, a slice**: O(1). Only the description is new, and the result
  shares its memory with the original.
- **`reshape`, `flatten`, `contiguous`**: O(1) when the order in memory fits, otherwise a copy, O(n) time and memory.
- **`clone`, `torch.tensor`, a move to another device**: always a copy, O(n).

One rearrangement therefore costs at most one copy, in its last step.

## Your turn

::: arrange
Two machines report how many parts they made in each of 12 hours, which are 3 shifts of 4 hours. Print a table with one
row per shift and one column per machine.

```python
import torch
parts = torch.arange(24).view(2, 12)
by_shift = parts.view(2, 3, 4)
totals = by_shift.sum(dim=2)
table = totals.transpose(0, 1)
print(table.tolist())
```
:::

::: exercise lten01 complete
Daily takings of several shops become one row per week and shop. The split is given; move and merge are yours.
:::

::: exercise lten02 write
A recorder writes its channels in turn. Cut the recording into frames in which every channel stands together. Before you
write any code, name the axes in the order in which the numbers lie, and in the order in which you want them.
:::

::: explain
`x` has shape (5, 3, 4), and `y = x.permute(1, 2, 0)` has shape (3, 4, 5). `y.view(3, 20)` raises an error, and
`y.reshape(3, 20)` works. Why, and what does `reshape` do that `view` refuses to do?
---
`permute` changes the order of the axes but leaves the numbers where they are. The last two axes of `y` are neighbours
now, but in memory they are far apart, and no single stride can walk through both. `view` never copies, so it raises an
error. `reshape` writes the numbers into a new block in reading order, which costs O(n), and its result no longer shares
memory with `x`.
:::

## How to recognise it

Whenever numbers must be **grouped differently** ("per day and not per station", "channel by channel", "one long row for
each ..."), name the axes as they lie and as you want them. Then split, move, merge. A shape alone proves nothing: say
which axis runs fastest. The error message "view size is not compatible with input tensor's size and stride" means that a
merge comes after a move.

It is the wrong tool when each row needs different positions, such as the three cheapest offers of every customer. No
order of axes describes that, and the lesson "Gather and scatter" takes over.

In the gym, "Tensor Basics: dtype, device, view vs reshape" (pt01) asks which calls copy, and "Reshape Gymnastics: Heads
and Patches" (pt02) lets you apply the three steps to the two rearrangements that attention and image models are built on.
