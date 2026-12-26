+++
id = "mat1"
title = "Matrices: rows, columns, mirrors and layers"
minutes = 45
tier = "core"
requires = ["pyds1", "run2"]
leads_to = ["alg79", "alg80", "alg92", "py10", "py14"]
summary = "Treat a matrix problem as index arithmetic: walk it in any order, mirror it in place, peel off a layer, and change it without reading your own writes."
+++

**After this lesson you can** write the index expression for a walk or a mirror of a matrix, do a mirror in
place with swaps, describe a ring by its four boundaries, and change a matrix according to its own old values
without spoiling them.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
A matrix is stored as a list of rows. What does this print?

```python
m = [[1, 2, 3],
     [4, 5, 6]]
rows, cols = len(m), len(m[0])
print(rows, cols, m[1][0], m[0][cols - 1])
```

`len(m)` counts the rows, 2, and `len(m[0])` is the length of the first row, so there are 3 columns.
`m[1][0]` takes row 1 first, which is `[4, 5, 6]`, and then item 0 of it: 4. If you answered 2, you read the
column first. The last column is `cols - 1`, so `m[0][cols - 1]` is the 3 at the end of the first row.
:::

## A matrix is a list of rows

Python has no matrix type of its own. A **matrix** (or grid) is a list whose items are lists of equal length,
the rows. `m[r][c]` is two steps: `m[r]` picks row `r`, a list, and `[c]` picks one item of that list. So the
**row comes first**, the other way round from the (x, y) of a drawing.

- `len(m)` is the number of rows, and `len(m[0])` the number of columns. Call them `rows` and `cols`.
- `m[r][c]` reads or writes one cell in O(1).
- Row `r` is an object, the list `m[r]`. A column is not an object. To get column `c` you have to visit
  every row: `[m[r][c] for r in range(rows)]` builds it as a new list in O(rows).
- A walk over all cells takes rows × cols steps. That is the size of the input, so it is the cheapest that
  any solution which looks at every cell can be.

**Building one.** The lesson "Change it, or make a new one?" showed the trap, and it is worth one more look,
because matrix code starts with this line.

::: predict
Both lines build a matrix of 2 rows and 3 columns that prints as `[[0, 0, 0], [0, 0, 0]]`. One cell of each
is then set to 7. What does this print?

```python
board = [[0] * 3] * 2
board[0][1] = 7
safe = [[0] * 3 for _ in range(2)]
safe[0][1] = 7
print(board[1], safe[1])
```

`[[0] * 3] * 2` builds one row and ties both positions of the outer list to it. Row 0 and row 1 of `board`
are two names for one list, so the 7 shows in both. The comprehension works out `[0] * 3` once for every
row, which gives two separate lists, and row 1 of `safe` keeps its zeros. Build every matrix the second way:
`[[0] * cols for _ in range(rows)]`.
:::

::: note Coming from NumPy
A list of lists is not an array. `m[r, c]` raises a `TypeError`: write `m[r][c]`. There is no `m[:, c]` for a
column and no `m.T`, and `m[0] + m[1]` joins two rows into one longer list. Nothing checks that the rows have
equal length. The index rules of this lesson are the ones that NumPy applies for you.
:::

## A walk in any order is index arithmetic

Two nested loops visit the cells row by row. Swap the two `for` lines and the same cells are visited column
by column. Every other order is a matter of working out `r` and `c` from the loop counters.

*Return the values of a matrix in snake order: the first row from left to right, the second from right to
left, the third from left to right again, and so on.*

In a row that runs backwards, step number `k` is at column `cols - 1 - k`: step 0 at the last column, step 1
at the one before it. Remember this expression. **The mirror image of position `k` in a row of length `cols`
is `cols - 1 - k`**, and nearly every matrix problem uses it somewhere.

::: trace grid=m
The ringed cell is the one that is read. Three times the view asks for the column in a row that runs
backwards.

```python
m = [[1, 2, 3],
     [4, 5, 6],
     [7, 8, 9]]
rows, cols = len(m), len(m[0])
out = []
for r in range(rows):
    for k in range(cols):
        if r % 2 == 0:
            c = k
        else:
            c = cols - 1 - k  #? c
        out.append(m[r][c])
print(out)
```

The loop counters ran the same way in every row. Only the expression that turns `k` into a column changed,
and with it the direction of the walk.
:::

## Cells that share a number: diagonals

Along a row `r` stays the same, along a column `c` does. Two more families of cells share a number:

```text
        r - c                              r + c

       c=0  c=1  c=2  c=3                 c=0  c=1  c=2  c=3
 r=0     0   -1   -2   -3           r=0     0    1    2    3
 r=1     1    0   -1   -2           r=1     1    2    3    4
 r=2     2    1    0   -1           r=2     2    3    4    5
```

A step down and to the right adds 1 to both `r` and `c`, so `r - c` does not change: the cells with the same
`r - c` form a **diagonal**. A step down and to the left adds 1 to `r` and takes 1 from `c`, so `r + c` does
not change: the cells with the same `r + c` form an **anti-diagonal**. The main diagonal is `r == c`. In a
square matrix of n rows the main anti-diagonal, from the top-right corner to the bottom-left one, is
`r + c == n - 1`. An exercise of the lesson on counting and grouping needed `r - c` as the key of a dict
that sends every point to its diagonal.

## A move is a rule for indexes

To mirror a matrix is to say where each value goes. Write the move as a rule: the value at `(r, c)` goes
to ...

| move | the value at `(r, c)` goes to |
|---|---|
| mirror left-right | `(r, cols - 1 - c)` |
| mirror top-bottom | `(rows - 1 - r, c)` |
| mirror along the main diagonal (square matrices) | `(c, r)` |

```text
 original       left-right      top-bottom      main diagonal
  1 2 3           3 2 1           7 8 9           1 4 7
  4 5 6           6 5 4           4 5 6           2 5 8
  7 8 9           9 8 7           1 2 3           3 6 9
```

Check a rule on one cell before you trust it. The 3 sits at `(0, 2)`: left-right sends it to
`(0, 3 - 1 - 2) = (0, 0)`, top-bottom to `(3 - 1 - 0, 2) = (2, 2)`, and the diagonal to `(2, 0)`. The
drawings agree. A harder move is two rules, one after the other: follow one cell through both to get the
rule of the whole move.

::: quiz
A matrix has 4 rows and 6 columns. It is mirrored top to bottom: the first row changes places with the last
one, the second with the one before the last. Where does the value at row 1, column 4 go?

- [ ] Row 1, column 1 :: That is the mirror from left to right: it keeps the row and sends column 4 to 6 - 1 - 4. A mirror from top to bottom keeps the column.
- [x] Row 2, column 4 :: Right. The column stays and the row becomes `rows - 1 - r`, which is 4 - 1 - 1.
- [ ] Row 3, column 4 :: That is `rows - r`. The rows are numbered from 0, so the last row is row 3, and row 0 goes there. Row 1 lands one row above it.
- [ ] Row 4, column 1 :: That swaps the two indexes, which is the mirror along the main diagonal. It keeps neither the row nor the column, and this matrix has no row 4.
:::

## In place: swap partners, and stop half-way

Building the mirrored matrix as a new one is direct: write every value to the cell that the rule names.
It costs a second matrix. To mirror **in place**, with O(1) extra memory, use what a mirror is: it pairs
every cell with a partner, and the partner of the partner is the cell itself. So each pair is swapped once.

```python
def mirror_left_right(m):
    rows, cols = len(m), len(m[0])
    for r in range(rows):
        for c in range(cols // 2):                         # one cell of each pair: the left half
            p = cols - 1 - c                               # the partner's column
            m[r][c], m[r][p] = m[r][p], m[r][c]
```

`range(cols // 2)` is the important part. With 5 columns it covers columns 0 and 1. Their partners are
columns 4 and 3, and column 2 is its own partner and stays where it is.

::: trace grid=m
Two cells are ringed in every round: the cell and its partner. Watch which columns the loop never visits as
`c`.

```python
m = [[1, 2, 3, 4, 5],
     [6, 7, 8, 9, 10]]
rows, cols = len(m), len(m[0])
for r in range(rows):
    for c in range(cols // 2):
        p = cols - 1 - c  #? p
        m[r][c], m[r][p] = m[r][p], m[r][c]  #? m[r]
print(m)
```

`c` took the values 0 and 1 only. Columns 3 and 4 were changed as partners, and the middle column was never
touched.
:::

::: predict
This loop runs `c` over all the columns, not over half of them. What does it print?

```python
m = [[1, 2, 3],
     [4, 5, 6]]
for r in range(2):
    for c in range(3):
        m[r][c], m[r][2 - c] = m[r][2 - c], m[r][c]
print(m)
```

Every pair is swapped twice: once when `c` is the left cell of the pair, and once more when `c` has come to
the right cell. The second swap undoes the first, so the matrix ends as it began. An in-place mirror must
visit one cell of each pair, which is half of the cells.
:::

Which half depends on the mirror. From left to right it is the columns left of the middle. For the main
diagonal, the partner of `(r, c)` is `(c, r)`: the cells on the diagonal are their own partners, and every
cell above the diagonal has its partner below it. Do that one by hand.

::: hand show=m grid=m
Mirror this grid along its main diagonal, the line from the top-left corner to the bottom-right corner: the
value at row r, column c changes places with the value at row c, column r. Go through the cells **above** the
diagonal row by row, each row from left to right, and for each of them click the two cells that swap. Press
Done when the whole grid is mirrored.

```python
m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
n = len(m)
for r in range(n):
    for c in range(r + 1, n):
        m[r][c], m[c][r] = m[c][r], m[r][c]  #! swap m[r][c], m[c][r]
```

Three swaps for nine cells: the three cells on the diagonal stay, and the other six form three pairs. The
first row of the grid is now its first column.
:::

## Layers: a ring and its four boundaries

Some problems work from the outside in: the outer **ring** of the matrix first, then the ring inside it. A
ring is fixed by four numbers. `top` and `bottom` are its first and last row, `left` and `right` its first
and last column. For the outer ring they are 0, `rows - 1`, 0 and `cols - 1`. For the next ring each of
them moves one step inwards.

Walked clockwise from the top-left corner, a ring is four stretches, and every corner belongs to exactly one
of them:

```text
           left                right
  top        A    A    A    A    A        A: the top row, left to right, all of it
             D    .    .    .    B        B: the right column downwards, below the corner
             D    .    .    .    B        C: the bottom row, right to left, without its right corner
  bottom     C    C    C    C    B        D: the left column upwards, between the two corners
```

The stretches have `cols`, `rows - 1`, `cols - 1` and `rows - 2` cells: 5 + 3 + 4 + 2 = 14 here. That
count already shows where the trouble is: for a single row it gives a stretch of -1 cells. In a ring of one
row, `top == bottom`, and "the bottom row" is the top row once more. In a ring of one column,
`left == right`, and "the left column" is the right column once more. Code that works in rings has to notice
both cases, and they are where such code usually goes wrong.

::: predict
`border_total` is meant to add up the cells on the outer ring of a matrix: the first and the last row, and
the first and the last column. What does this print?

```python
def border_total(m):
    rows, cols = len(m), len(m[0])
    total = 0
    for c in range(cols):
        total += m[0][c] + m[rows - 1][c]
    for r in range(1, rows - 1):
        total += m[r][0] + m[r][cols - 1]
    return total

print(border_total([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), border_total([[1, 2, 3]]))
```

For the 3 x 3 matrix the function is right: 1 + 2 + 3 and 7 + 8 + 9 from the two rows, then 4 and 6 from the
sides, 40 in all. For the single row it prints 12, and the ring of that matrix adds up to 6. With one row,
`m[0]` and `m[rows - 1]` are the same row, and the first loop counts it twice. The same mistake waits in the
second loop when there is one column.
:::

::: hand show=m,out grid=m shade=m[done]
Walk this grid in a spiral. Start at the top-left cell and go clockwise along the outer ring: the top row to
the right, the right column down, the bottom row to the left, the left column up. Then go on in the same way
with what is left inside. Click every cell once, in the order of the walk. The cells that you have visited
are filled. Press Done when no cell is left.

```python
m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
path = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), (1, 1)]
done = []
out = []
for r, c in path:
    out.append(m[r][c])  #! pick m[r][c]
    done.append((r, c))
```

The left column gave only one cell, the 4: its two corners had been taken by the bottom row and by the top
row. The ring inside was a single cell, which is a single row and a single column at once.
:::

## Changing a matrix that you are still reading

*Ink spreads to the right. `m` holds 1 in a cell with ink and 0 in a dry cell. In one step, every dry cell
whose left neighbour has ink gets ink as well. Change `m` in place.*

::: quiz
This function is meant to do one step of the ink: every cell whose left neighbour holds 1 becomes 1. What is
the row `[1, 0, 0, 0]` after one call?

```python
def spread_right(m):
    for r in range(len(m)):
        for c in range(len(m[0]) - 1):
            if m[r][c] == 1:
                m[r][c + 1] = 1
```

- [ ] `[1, 0, 0, 0]` :: The first round finds `m[r][0] == 1` and writes to column 1, so the row does change.
- [ ] `[1, 1, 0, 0]` :: That is what one step should give. Trace the loop: when `c` is 1, which value does `m[r][1]` hold by then?
- [ ] `[0, 1, 0, 0]` :: Nothing in the loop sets a cell to 0. A cell with ink keeps it.
- [x] `[1, 1, 1, 1]` :: Right. The pass writes a 1 into column 1 and reads that 1 in the next round, as if it had been there from the start. The ink runs to the end of the row in a single step.
:::

The pass reads cells that it has written itself, and a 1 that it wrote a moment ago looks exactly like a 1
that was there at the start. A mirror did not have this problem: a swap moves two old values, and no later
swap reads those cells. Here the new value of a cell depends on the **old** value of a neighbour, so the old
values have to survive until all of them have been read. There are two ways out.

**Collect first, change afterwards.** The first pass only reads and notes down what has to change. The second
only writes.

```python
def spread_right(m):
    todo = []
    for r in range(len(m)):                        # 1. collect: read only
        for c in range(len(m[0]) - 1):
            if m[r][c] == 1:
                todo.append((r, c + 1))
    for r, c in todo:                              # 2. change: write only
        m[r][c] = 1
```

**Mark with a value that cannot occur, clean up afterwards.** The first pass writes a mark, here 2 for "new
in this step", that none of its own tests takes for old ink. The second pass turns the marks into the real
value. Run it. Then write a 1 in place of the 2 in the line `m[r][c + 1] = 2` and run it again: the mark has
become a value that the test takes for old ink, and the first row fills up.

```python run
def spread_right(m):
    for r in range(len(m)):                        # 1. mark: 2 is not 1, so it does not spread
        for c in range(len(m[0]) - 1):
            if m[r][c] == 1 and m[r][c + 1] == 0:
                m[r][c + 1] = 2
    for r in range(len(m)):                        # 2. clean up
        for c in range(len(m[0])):
            if m[r][c] == 2:
                m[r][c] = 1

m = [[1, 0, 0, 0],
     [0, 0, 1, 0]]
spread_right(m)
print(m)
```

Collecting costs extra memory for every change that is noted down, up to one entry for each cell. Marking
costs O(1) extra memory, and it needs a spare value and tests that know what the mark means. A third way is
the contract "make a new one" from the lesson "Change it, or make a new one?": read the old matrix, write
into a copy, and pay for a second matrix.

When a rule looks at the neighbours of a cell, some of them may lie outside the matrix. Test
`0 <= r < rows and 0 <= c < cols` before you index. Python will not warn you: `m[-1]` raises nothing, it is
the last row.

## What it costs

Every walk, mirror and step in this lesson visits each cell a fixed number of times: **O(rows × cols)**
time. That is linear in the size of the input. Call it quadratic only for a square matrix, when you mean n²
for n rows. The memory is where the solutions differ: a swap in place needs O(1) extra, a list of collected
changes up to O(rows × cols), and a new matrix exactly that.

## Your turn

::: arrange
Build a function that returns the values of a matrix one anti-diagonal after the other: first the cell with
`r + c == 0`, then the cells with `r + c == 1` from the top down, and so on.

```python
def by_anti_diagonals(m):
    rows, cols = len(m), len(m[0])
    out = []
    for d in range(rows + cols - 1):
        for r in range(rows):
            c = d - r
            if 0 <= c < cols:
                out.append(m[r][c])
    return out

print(by_anti_diagonals([[1, 2, 3], [4, 5, 6]]))
```
:::

::: exercise lmat01 complete
A mirror in place along the other diagonal. The loops and the swap are given. Work out the rule for the
partner of a cell, and which cells make up the half that the loop must cover.
:::

::: exercise lmat02 write
One step of a fire in a forest: every new value depends on the old values of the neighbours. Decide first
where the old values live while you write the new ones.
:::

::: explain
A left-right mirror can be done in place by swapping pairs of cells. One step of "every dry cell next to an
ink cell gets ink" goes wrong when a single pass writes into the matrix it is reading. Why is the first safe
and the second not, and why must the loop of the mirror cover only half of the cells?
---
A swap moves two old values to their final places, and no later swap reads those two cells, so nothing that
is still needed is lost. In the ink step the new value of a cell depends on the old value of a neighbour:
once the pass has written a cell, a later round reads the new value as if it were old, and the ink spreads
too far. The old values must be kept until all have been read, by collecting the changes first or by marking
them with a value that the tests can tell apart. The mirror covers half of the cells because every pair must
be swapped exactly once: a loop over all cells meets each pair twice, and the second swap undoes the first.
:::

## How to recognise it

A matrix problem rarely needs a clever data structure. It needs the right index expressions and no
off-by-one mistake. Before you write the loops:

- For a move, write down where `(r, c)` goes, and check the rule on a corner and on one more cell.
- For a job in place, find the partner of each cell and loop over one cell of every pair.
- For a walk in rings, name the four boundaries, and try your plan on a single row and on a single column.
- When new values depend on old neighbours, decide where the old values live while you write.

Index arithmetic is not the tool when the question is which cells are connected: islands, regions, the
shortest way through a maze. Those treat the grid as a graph and search it, which is the module on graphs.

Next, in the gym: py10 (Grid Helpers) builds grids safely and writes moves as functions that return a new
grid. py14 (A Small Matrix Class) wraps a list of rows in a class. alg79 (Rotate an Image In Place) is a
move whose rule you have to work out and then carry out with swaps. alg80 (Spiral Matrix) walks ring after
ring. alg92 (Set Matrix Zeroes) changes a matrix according to its own old values.
