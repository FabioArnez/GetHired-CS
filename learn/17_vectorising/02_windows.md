+++
id = "vec2"
title = "Windows without a loop"
minutes = 50
tier = "core"
requires = ["arr1", "arr3", "arr4", "vec1"]
leads_to = ["np06", "np15", "pt16"]
summary = "Count the windows that fit, name them all with one array of positions, and compute one value per window."
+++

**After this lesson you can** say how many windows fit before you write any code, put all of them into one array
without a loop, and compute a statistic or a weighted sum for every window at once.

## Start with a guess

A **window** is a stretch of neighbouring numbers. It has a **size** (how many numbers it covers) and moves along by
a **step**. Before any formula, count with your fingers; a wrong answer is fine.

::: quiz
An array holds 10 numbers. A window covers 4 neighbouring numbers. The first window starts at position 0, and each
next one starts 3 positions further on. How many whole windows fit?

- [ ] 2 :: 10 // 4 counts windows that do not overlap. Here a window starts every 3 positions, so neighbours share a number.
- [x] 3 :: They start at 0, 3 and 6. The last one covers positions 6 to 9 and ends exactly at the last number.
- [ ] 4 :: The fourth would start at position 9 and need positions 9 to 12. The array ends at 9.
- [ ] 7 :: That many windows fit when each starts 1 position after the one before. Here the step is 3.
:::

## Count first

Draw it once, and the formula writes itself. Here are the 10 numbers, size 4 and step 3:

```text
position    0  1  2  3  4  5  6  7  8  9
start 0     #  #  #  #
start 3              #  #  #  #
start 6                       #  #  #  #      the last start with room for 4 numbers: 10 - 4 = 6
```

- **The last possible start.** A window of size k needs k positions, so in n numbers the last one can start at
  position n - k.
- **How many starts.** The starts are 0, s, 2s, ... up to n - k. Start 0 always counts, and after it there is one
  more for every whole step that fits into n - k. That makes `(n - k) // s + 1`.

The `//` rounds down, and that has a meaning: with 9 numbers in place of 10, the window at start 6 would stick out.
`(9 - 4) // 3 + 1` is 2, and the last two numbers are in no window at all.

**Padding** puts p extra zeros at both ends, so that windows can also be centred on the first and last numbers.
Nothing new happens to the count: the array is longer, with n + 2p numbers in place of n.

```text
number of windows = (n + 2 * p - k) // s + 1

5 numbers, p = 1, k = 3, s = 2:     (5 + 2 - 3) // 2 + 1 = 3

padded      0  7  2  9  4  6  0
start 0     #  #  #
start 2           #  #  #
start 4                 #  #  #
```

With step 1 and an odd size, padding by `(k - 1) // 2` gives exactly n windows, one centred on every number.

::: predict
`np.pad(x, p)` returns a longer array with `p` zeros at both ends. Work out the number of windows and the last one.

```python
import numpy as np

x = np.pad(np.arange(1, 8), 2)
k, s = 4, 3
starts = np.arange(0, len(x) - k + 1, s)
last = starts[-1]
print(len(starts), x[last : last + k].tolist())
```

The padded array is 0 0 1 2 3 4 5 6 7 0 0, that is 7 + 2 * 2 = 11 numbers. The last possible start is 11 - 4 = 7,
the starts are 0, 3 and 6, and `(11 - 4) // 3 + 1` is 3. The window at 6 holds 5, 6, 7 and one zero. The last zero
is in no window.
:::

## Name every window by its start

A loop over the starts would cut one window per round. Instead, build **all positions of all windows** in one array,
and pick with it. Four steps:

1. **Count** the windows with the formula.
2. **Starts**: one number per window, `s * np.arange(count)`, shape (windows,).
3. **Positions**: start plus offset. Every start meets every offset 0 to k - 1, so make the starts a column and let
   broadcasting do the rest: `starts[:, None] + np.arange(k)`, shape (windows, k).
4. **Pick and reduce**: `x[positions]` has the same shape as `positions`, one window per row. A statistic per window
   is a reduction along the last axis.

```text
starts[:, None]      np.arange(3)        positions
(4, 1)               (3,)                (4, 3)
0                                        0  1  2
2               +    0  1  2       =     2  3  4
4                                        4  5  6
6                                        6  7  8
```

As an example take the **median**, the middle value of the sorted window. It is a good way to remove single wild
readings from a signal, because one wild value is never in the middle.

::: trace table=x
One window per row. Watch the shapes: (4,), then (4, 3), then (4,) again.

```python
import numpy as np

x = np.array([3, 1, 4, 9, 5, 6, 2, 7, 2])
k, s = 3, 2
count = (len(x) - k) // s + 1  #? count
starts = s * np.arange(count)
offsets = np.arange(k)
positions = starts[:, None] + offsets  #? positions[1]
windows = x[positions]  #? windows[2]
middle = np.median(windows, axis=1)  #? middle
```

The loop over windows has become an axis: axis 0 of `windows` says which window, axis 1 says where in the window.
The 9 is in the second window and does not reach the result.
:::

Because you choose the starts, they need not be evenly spaced. The same line cuts a window around every event, or
looks back from it.

::: predict
Two events happened at positions 2 and 5. What does this print?

```python
import numpy as np

x = np.array([5, 7, 1, 8, 2, 6])
events = np.array([2, 5])
back = events[:, None] - np.arange(3)
print(x[back].tolist())
```

The positions are 2, 1, 0 for the first event and 5, 4, 3 for the second: the event itself, then one step back, then
two. So each row holds the last three values, newest first: `[[1, 7, 5], [6, 2, 8]]`. If you wrote them oldest first,
look at the offsets again: 0 comes first, and it stands for the event itself.
:::

## The same windows without copying

`x[positions]` copies: every number is stored once for each window that covers it. NumPy can also give you the
windows as a **view**, an array that shares its memory with `x`:

```python run
import numpy as np

x = np.arange(100_000)
k = 50

positions = np.arange(len(x) - k + 1)[:, None] + np.arange(k)
copied = x[positions]
view = np.lib.stride_tricks.sliding_window_view(x, k)

print(copied.shape, view.shape, np.array_equal(copied, view))
print(f"x itself:  {x.nbytes / 1e6:6.1f} MB")
print(f"positions: {positions.nbytes / 1e6:6.1f} MB, and the copied windows as much again")
print("the view shares memory with x:", np.shares_memory(view, x))
try:
    view[0, 1] = -1
except ValueError as err:
    print("writing into the view:", err)
```

`sliding_window_view(x, k)` always uses step 1, so it has n - k + 1 rows; for a larger step, keep only the rows you
need. **Do not write into it.** Position 1 of window 0 and position 0 of window 1 are the same number in memory, so
one write would change several windows. That is why NumPy hands the view out as read-only.

What does it cost? The windows are free as a view, but the **statistic is not**: it still reads k numbers per window,
windows * k in all. For sums and means there is a faster way with running totals, whose work does not grow with k;
np06 asks for it.

::: quiz
`x` holds one million numbers. You need the largest value in every window of 100 numbers, step 1. Plan A picks the
windows with an array of positions, plan B uses `sliding_window_view`. Both then call `.max(axis=1)`. How do they
differ?

- [ ] Not at all, since both pick regular stretches of `x` :: Picking with an array of positions makes a new block of numbers, however regular the positions are.
- [ ] B is wrong at the edges, because it adds zeros there :: Neither plan pads. Both give the 999 901 windows that fit.
- [ ] B has to look at one million numbers only, A at 100 million :: The view saves memory, not reading. Its `max` still goes through 100 numbers for each window.
- [x] A fills memory with about 100 million positions and as many values, B with neither :: A stores 999 901 * 100 positions and then copies as many values. B only describes the block that is already there. The work for the maximum is the same.
:::

## A weighted window

Often the numbers in a window should not count equally. Give each place in the window a **weight**, multiply place by
place and add up. For the window 2, 6, 4 and the weights 0.25, 0.5, 0.25:

```text
0.25 * 2  +  0.5 * 6  +  0.25 * 4  =  4.5          the centre counts most: a gentle smoothing
```

That is a row times a vector. With all windows as rows, (windows, k), and one vector of weights, (k,), a single
matrix product gives one number per window, (windows,).

The weights decide what the window looks for. Equal weights of 1/k give the mean. Weights that add up to 0 ignore
the level of the signal and answer only to a change. A **convolution layer** in a neural network computes exactly
this: it slides one set of weights over its input and multiplies and adds in every window. It has many such sets side
by side, and it learns the weights from data. How many weights a set has depends on k, never on the length of the input.

::: quiz
Every row of an array `windows`, of shape (98, 3), holds three neighbouring readings, oldest first. You want one
number per row: how far the newest reading lies above the mean of the two before it. Which weights do that in the
product `windows @ weights`?

- [ ] `[0.5, 0.5, -1]` :: Try the row 2, 4, 10. The newest reading is far above the other two, so the result should be positive.
- [x] `[-0.5, -0.5, 1]` :: Row 2, 4, 10 gives -1 - 2 + 10 = 7, and the mean of 2 and 4 is 3, which is 7 below 10. The weights add up to 0, so a constant signal gives 0.
- [ ] `[-1, -1, 1]` :: Try a constant signal, 4, 4, 4. The newest reading is not above the others, so the result should be 0.
- [ ] `[1, -0.5, -0.5]` :: The rows are ordered oldest first. Which place holds the newest reading?
:::

## Two axes: a window is a block

On a grid, a window is a small block: some rows by some columns. It moves in two directions, and each direction has
its own count, with the same formula. Name a block by its **top left cell**. For a grid of 4 by 5 and a block of
2 by 3 that moves by 1 in both directions, the top left cell can be in row 0 to 2 and in column 0 to 2:

```text
the block with top left cell (1, 2)

.  .  .  .  .         rows:     (4 - 2) // 1 + 1 = 3
.  .  #  #  #         columns:  (5 - 3) // 1 + 1 = 3
.  .  #  #  #
.  .  .  .  .         3 * 3 = 9 blocks
```

Now you find all the blocks, with another size and another step.

::: hand show=grid,corners
A window of **2 rows by 2 columns** moves over this grid of 4 rows and 5 columns. It moves **2 columns** at a time to
the right, and **1 row** at a time downwards, and starts in the top left corner of the grid. Only whole windows count:
none may stick out. Click the **top left cell** of every window, from left to right, the top row of windows first. The
list `corners` collects them. You are finished when no further window fits.

```python
import numpy as np

grid = np.arange(1, 21).reshape(4, 5)
corners = []
for top in range(0, 4 - 2 + 1, 1):
    for left in range(0, 5 - 2 + 1, 2):
        corners.append(int(grid[top, left]))  #! pick grid[top, left]
```

Down: (4 - 2) // 1 + 1 = 3 rows of windows. To the right: (5 - 2) // 2 + 1 = 2, because a window that starts in
column 4 would need a column 5. That gives an array of windows with shape (3, 2), and the last column of the grid is
in none of them.
:::

`sliding_window_view` takes a block size as well, one length per axis, again with step 1. The result has four axes:
the first two say **which** window, the last two say **where in** the window. A statistic per window then reduces the
last two axes together, and a weighted window needs one weight for each cell of the block.

::: predict
Count the windows in each direction, then append the size of the window.

```python
import numpy as np

grid = np.zeros((4, 6))
blocks = np.lib.stride_tricks.sliding_window_view(grid, (2, 3))
print(blocks.shape)
```

Down there are 4 - 2 + 1 = 3 places, to the right 6 - 3 + 1 = 4. Each window is 2 by 3. So the shape is
`(3, 4, 2, 3)`: which window first, then the cell inside it.
:::

## Your turn

::: arrange
For every stretch of three neighbouring readings, count how many of the three are above 5.

```python
import numpy as np
x = np.array([7, 2, 9, 8, 6])
starts = np.arange(len(x) - 3 + 1)
positions = starts[:, None] + np.arange(3)
high = x[positions] > 5
print(high.sum(axis=1).tolist())
```
:::

::: exercise lvec03 complete
How much does a signal move inside each window? The count is given; you name the windows and reduce them.
:::

::: exercise lvec04 write
Find a short pattern in a long signal. Think of the array of all windows first: what do you compare it with, and what
has to be true for a whole row?
:::

::: explain
The number of windows of size k with step s in n numbers is `(n - k) // s + 1`. Say in your own words what `n - k`
stands for, why the division rounds down, and where the `+ 1` comes from.
---
n - k is the last position at which a whole window can start, because a window needs k positions from its start. The
division counts how many steps of s fit into that distance; it rounds down because a step that goes past the last
possible start gives a window that sticks out. The + 1 is the window at position 0, which is there before any step.
:::

## How to recognise it

"For every stretch of k consecutive ...", "at each position, look at the neighbours", "every patch of the image": these
are windows. Say the count first, aloud, with the formula. Then decide what happens inside one window: a statistic is
a reduction along the last axis, a weighted sum is a product with the weights.

It does not apply when the stretches have different lengths, or when the groups are not neighbours in the array;
then you need labels and a sum per group, as in the lesson "Sums and means per group". And when windows do not
overlap at all (step equal to size), a reshape is enough.

In the gym, np06 (Sliding Windows and 1-D Convolution) starts with one axis. np15 (Conv2d via im2col, and Max
Pooling) goes on to images with channels, and pt16 (Conv2d via unfold) does the same with PyTorch.
