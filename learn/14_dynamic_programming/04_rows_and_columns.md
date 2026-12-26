+++
id = "dp4"
title = "Tables with rows and columns: grids and two strings"
minutes = 45
tier = "core"
requires = ["dp1", "graph2"]
leads_to = ["alg73", "alg71"]
summary = "Fill a table with rows and columns: for the best way across a grid, and for a question about two strings, with a row and a column that stand for 'nothing yet'."
+++

**After this lesson you can** set up a table with rows and columns for the cells of a grid and for the prefixes
of two strings: fill it for the best way across a grid, read that way back from the finished table, and fill it
for two strings with a row and a column that stand for "no letters yet".

## Start with a guess

Try the question below before you read on. A wrong guess is fine: it shows which short cut you would have
taken.

::: quiz
A walker crosses this field from the top-left cell to the bottom-right cell. Every step goes one cell to the
right or one cell down. Every cell the walker stands on costs the number in it, the first and the last cell
included. What does the cheapest crossing cost?

```text
    1  2  8
    4  9  7
    1  1  1
```

- [ ] 19 :: That is the walker who always steps to the cheaper of the two next cells: right to the 2, right to the 8, and then the 7 cannot be avoided. Two cheap steps led into the expensive corner. Try a first step that looks worse.
- [x] 8 :: Yes: down, down, right, right, over 1, 4, 1, 1 and 1. The first step goes to the 4 although the 2 is cheaper, because the cheap bottom row lies behind the 4.
- [ ] 6 :: A crossing stands on five cells, and the five cheapest cells of the field add up to 6. But the 2 and the three 1s of the bottom row do not lie on one way: after the 2, a walker cannot get back to the left column.
- [ ] 7 :: You found the right way and left out one of its cells. The cell the walker starts on is paid for as well.
:::

## Three tools that do not fit

Three tools from earlier lessons come to mind, and none of them fits.

- **A fill.** The lesson "Grids are graphs: flood fill" walked a grid to find out which cells can be reached.
  Here every cell can be reached, the goal too, and by many ways. The question is which way is the cheapest,
  and a fill does not compare ways.
- **Every way, one by one.** Each way makes the same steps in another order: rows − 1 steps down and cols − 1
  steps to the right. The 3 by 3 field has 6 ways. A field of 10 by 10 has 48 620, and a field of 20 by 20 has
  more than 35 000 million.
- **The cheaper neighbour at every step.** That is the 19 of the question above. A rule that looks one step
  ahead is called **greedy**, and here it fails because a step is paid for by everything that comes after it.

What helps is something the many ways have in common: thousands of them run through the same cell, and from
that cell on they all face the same question. That is a repeated subproblem, and the lesson "From recursion to
a table" answers a repeated subproblem once and keeps the answer in a cell.

## A cell of the table for every cell of the field

In the lesson "From recursion to a table" a subproblem was a position in a list, and the table was a list.
Here a subproblem is a position in a grid, a row and a column. So the table has **rows and columns**: it is a
list of rows like the grid itself, with one cell for every cell of the field. The five questions:

1. **What does a cell mean?** `dp[r][c]` is the cost of the cheapest way from the top-left cell to the cell in
   row `r` and column `c`, both ends included.
2. **Which earlier cells does it need?** Look at the last step. The walker came into the cell from above or
   from the left, and paid at best `dp[r - 1][c]` or `dp[r][c - 1]` to get there. So the cell holds its own cost
   plus the smaller of the two.
3. **Where does it start?** `dp[0][0]` is the cost of the first cell. A cell of the first row has no cell above
   it, so the only way to it runs along the row: each holds the cell on its left plus its own cost. In the
   same way the first column is filled from the top down.
4. **In which order is it filled?** Row by row from the top, each row from left to right. The cell above is in
   a finished row, and the cell on the left was written one step earlier. Column by column would do as well:
   any order is right in which a cell comes after the cell above it and the cell on its left.
5. **Where is the answer?** In the bottom-right cell, the cheapest way to the goal.

```python
def cheapest_crossing(field):
    rows, cols = len(field), len(field[0])
    dp = [[0] * cols for _ in range(rows)]          # 1. dp[r][c]: the cheapest way to (r, c)
    dp[0][0] = field[0][0]                          # 3. the start ...
    for c in range(1, cols):
        dp[0][c] = dp[0][c - 1] + field[0][c]       #    ... the first row: only from the left
    for r in range(1, rows):
        dp[r][0] = dp[r - 1][0] + field[r][0]       #    ... the first column: only from above
    for r in range(1, rows):                        # 4. row by row
        for c in range(1, cols):                    # 2. from above or from the left:
            dp[r][c] = field[r][c] + min(dp[r - 1][c], dp[r][c - 1])
    return dp[rows - 1][cols - 1]                   # 5. the bottom-right cell
```

The field of the opening question and its table:

```text
    field            dp
    1  2  8           1   3  11
    4  9  7           5  12  18
    1  1  1           6   7   8
```

The middle cell is 9 + min(3, 5) = 12: its own cost and the cheaper of the cell above and the cell on the left.
The bottom row grows by 1 per cell, and the corner holds the answer, 8.

Now step through a field of three rows and four columns. In this version the `min` is written out as an `if`,
so that the drawing can show which of the two neighbours a value came from.

::: trace grid=field table=dp
First the base cases: the first row, then the first column. After that every cell compares the cell above it
with the cell on its left. Both are marked "read next" before the comparison.

```python
field = [[7, 1, 3, 9], [5, 5, 8, 6], [8, 1, 3, 4]]
rows, cols = 3, 4
dp = [[0] * cols for _ in range(rows)]
dp[0][0] = field[0][0]
r = 0
for c in range(1, cols):
    dp[r][c] = dp[r][c - 1] + field[r][c]
c = 0
for r in range(1, rows):
    dp[r][c] = dp[r - 1][c] + field[r][c]
for r in range(1, rows):
    for c in range(1, cols):
        if dp[r - 1][c] < dp[r][c - 1]:
            dp[r][c] = dp[r - 1][c] + field[r][c]  #? dp[r][c]
        else:
            dp[r][c] = dp[r][c - 1] + field[r][c]  #? dp[r][c]
print(dp[-1][-1])
```

The cheapest crossing costs 21. Every cell was written once, from cells that were finished. A walker who
takes the cheaper neighbour at every step pays 26 on this field.
:::

::: predict
`field[r][c]` is the cost of standing on a cell. A way goes from the top-left cell to the bottom-right cell in
steps to the right or down. Work out the list this program prints: the last row of the table.

```python
def crossing_table(field):
    rows, cols = len(field), len(field[0])
    dp = [[0] * cols for _ in range(rows)]
    dp[0][0] = field[0][0]
    for c in range(1, cols):
        dp[0][c] = dp[0][c - 1] + field[0][c]
    for r in range(1, rows):
        dp[r][0] = dp[r - 1][0] + field[r][0]
    for r in range(1, rows):
        for c in range(1, cols):
            dp[r][c] = field[r][c] + min(dp[r - 1][c], dp[r][c - 1])
    return dp

print(crossing_table([[3, 1, 4, 1], [2, 7, 1, 8]])[-1])
```

The first row is a running total: 3, 4, 8, 9. The second row starts with 3 + 2 = 5. Then 7 + min(4, 5) = 11,
then 1 + min(8, 11) = 9, then 8 + min(9, 9) = 17. If you got 12 for the second cell, you added the 7 to the 5
on its left without looking at the 4 above it: a cell takes the cheaper of its two neighbours.
:::

**What it costs.** One cell for every cell of the field, and a fixed amount of work for each: **O(rows × cols)
time and space**. For the field of 20 by 20 that is 400 cells in place of 35 000 million ways.

## Reading the way back from the table

The corner holds what the cheapest way costs. The way itself can be read from the finished table, without
storing anything more: walk **backwards** from the corner, and at every cell ask where its value came from.

1. **Start in the bottom-right cell.**
2. **Go to the cheaper neighbour**: the cell above or the cell on the left, whichever holds the smaller number.
   That is the neighbour the `min` chose. In the first row only the left is there, in the first column only
   the cell above.
3. **Stop in the top-left cell.** The cells you passed, read in the other direction, are the way.

If both neighbours hold the same number, both lie on a cheapest way, and either may be taken. In the table of
the opening question the walk goes 8, 7, 6, 5, 1: along the bottom row and up the first column.

::: hand show=field,dp,path grid=field table=dp
`field` holds the cost of every cell. The table `dp` is filled in: `dp[r][c]` is the cost of the cheapest way
from the top-left cell to the cell in row r and column c, in steps to the right or down, every cell on the way
counted. Click the cells of `dp` that lie on the cheapest way to the bottom-right cell, backwards: first the
bottom-right cell, last the top-left cell. From a cell go to the cell above it or to the cell on its left,
whichever holds the smaller number. In row 0 only the cell on the left is there, in column 0 only the cell
above. No two such neighbours hold the same number in this table. `path` collects the cells. Press Done when
you have clicked the top-left cell.

```python
field = [[1, 5, 5, 1],
         [1, 2, 5, 3],
         [5, 1, 6, 1],
         [1, 4, 6, 2]]
rows, cols = len(field), len(field[0])
dp = [[0] * cols for _ in range(rows)]
dp[0][0] = field[0][0]
for c in range(1, cols):
    dp[0][c] = dp[0][c - 1] + field[0][c]
for r in range(1, rows):
    dp[r][0] = dp[r - 1][0] + field[r][0]
for r in range(1, rows):
    for c in range(1, cols):
        dp[r][c] = field[r][c] + min(dp[r - 1][c], dp[r][c - 1])
path = []
r, c = rows - 1, cols - 1
path.append((r, c))  #! pick dp[r][c]
while r > 0 or c > 0:
    if r == 0:
        c -= 1
    elif c == 0:
        r -= 1
    elif dp[r - 1][c] < dp[r][c - 1]:
        r -= 1
    else:
        c -= 1
    path.append((r, c))  #! pick dp[r][c]
```

Seven cells, and the way they spell, read from the start: down, right, down, right, right, down. You compared
numbers in `dp`, never in `field`: the cheap 1 in the top-right corner of the field is no temptation for a
walk that reads the table.
:::

## Two strings: a cell for every pair of prefixes

A table with rows and columns is also the tool when the input is two sequences, most often two strings.

*How long is the longest run of letters that two words share, letter for letter and without gaps? `sing` and
`wings` share `ing`, so the answer for them is 3.*

Two numbers change again: how far you have read in the first word, and how far in the second. The first so
many letters of a word are a **prefix** of it, so a cell stands for a pair of prefixes.

1. **What does a cell mean?** `dp[i][j]` is about the first `i` letters of `a` and the first `j` letters of
   `b`: it is the length of the longest run that both of these prefixes **end with**. The prefixes `sin` and
   `win` both end with `in`, so their cell holds 2. The prefixes `sin` and `wing` end with different letters:
   0.
2. **Which earlier cells does it need?** The last letters of the two prefixes are `a[i - 1]` and `b[j - 1]`.
   If they differ, the cell is 0. If they are equal, the shared ending is one letter longer than the shared
   ending of the two prefixes without their last letters: `dp[i - 1][j - 1] + 1`. That cell is the neighbour on
   the diagonal, up and to the left.
3. **Where does it start?** With the empty prefix. The table gets one row and one column more than there are
   letters: row 0 means "no letters of `a` yet" and column 0 means "no letters of `b` yet", and all their cells
   are 0, because nothing is shared with an empty word.
4. **In which order is it filled?** Row by row. A cell needs one cell of the row above.
5. **Where is the answer?** A shared run may end anywhere in the two words, so the answer is the **largest
   cell** of the table. The bottom-right cell only says how the two whole words end.

The extra row and column do real work. Without them the first letter of each word would need a special case,
because there is no cell on the diagonal before it. With them, `dp[i - 1][j - 1]` exists for every letter, and
one line fills the whole table. The price is a shift that you have to keep in mind: row `i` belongs to the
letter `a[i - 1]`.

```python
def longest_shared_run(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]    # 1. and 3.: row 0 and column 0 stay 0
    best = 0
    for i in range(1, len(a) + 1):                          # 4. row by row
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:                        # 2. equal last letters:
                dp[i][j] = dp[i - 1][j - 1] + 1             #    one more than the diagonal cell
                best = max(best, dp[i][j])                  # 5. the largest cell so far
    return best
```

The finished table for `sing`, whose letters stand beside the rows, and `wings`, whose letters stand above the
columns:

```text
             w   i   n   g   s
         0   0   0   0   0   0
     s   0   0   0   0   0   1
     i   0   0   1   0   0   0
     n   0   0   0   2   0   0
     g   0   0   0   0   3   0
```

The run `ing` shows as the diagonal 1, 2, 3, and the answer is the 3. The bottom-right cell is 0, because `g`
and `s` differ.

::: trace table=dp labels=dp[a,b] hide=a,b
The letters of `a` stand beside the rows and the letters of `b` above the columns. When two letters are equal,
watch which cell is marked "read next": the diagonal neighbour.

```python
a = "tan"
b = "ants"
dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
best = 0
for i in range(1, len(a) + 1):
    for j in range(1, len(b) + 1):
        if a[i - 1] == b[j - 1]:
            dp[i][j] = dp[i - 1][j - 1] + 1  #? dp[i][j]
            if dp[i][j] > best:
                best = dp[i][j]
print(best)
```

Three pairs of equal letters. The `t` read a 0 of row 0 on its diagonal and the `a` a 0 of column 0: the
cells for "no letters yet" made both of them ordinary cases. Only the `n` found a 1 on its diagonal, the `a`
before it in both words, and made it 2.
:::

::: quiz
Two words `a` and `b` get a table with `len(a) + 1` rows and `len(b) + 1` columns. Row 0 and column 0 stand for
"no letters yet", and the cell `dp[i][j]` is about the first `i` letters of `a` and the first `j` letters of
`b`. Which two letters does the loop compare when it fills `dp[i][j]`?

- [ ] `a[i]` and `b[j]` :: The first `i` letters of `a` are `a[0]` to `a[i - 1]`, so `a[i]` is the letter after the prefix. In the last row, where `i` is `len(a)`, there is no `a[i]` and the program stops with an `IndexError`.
- [x] `a[i - 1]` and `b[j - 1]` :: Right: the last letter of each prefix. A prefix of `i` letters ends at index `i - 1`, because indexes start at 0 while row 0 is taken by the empty prefix.
- [ ] `a[i + 1]` and `b[j + 1]` :: That is two letters past the end of each prefix. Count on a small case: the first 1 letter of `a` is `a[0]`, so which index does row 1 belong to?
:::

::: predict
`dp[i][j]` is the length of the longest run of letters that the first `i` letters of `a` and the first `j`
letters of `b` both end with. Work out the two numbers this program prints.

```python
def shared_run_table(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
    return dp

dp = shared_run_table("lint", "tin")
print(max(max(row) for row in dp), dp[4][3])
```

The two words share `in`: the `i` of both gives a 1, and the `n` after it finds that 1 on its diagonal and
makes it 2. That is the largest cell. `dp[4][3]`, the bottom-right cell, compares the last letters `t` and `n`
and is 0. If you answered 3 for the first number, you counted the `t` as well: both words have a `t`, an `i`
and an `n`, but a run has no gaps and keeps its order, and `tin` does not occur in `lint`.
:::

## Two rows are enough

Look at what a row reads: only the row above it. Once row `i` is filled, row `i - 1` is never read again. So
the program can keep two rows, the one it reads and the one it writes, and let the second become the first
when a row is finished.

```python
def longest_shared_run(a, b):
    best = 0
    prev = [0] * (len(b) + 1)               # the row above: at first row 0, "no letters of a"
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)            # a fresh row; its cell 0 is column 0
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    return best
```

**What it costs.** Words of n and m letters give (n + 1) × (m + 1) cells with a fixed amount of work each:
**O(n × m) time**. The space is O(n × m) for the whole table and **O(m)** with two rows. The same works for the
crossing: its cells read only the row above and the row they are in. Keep the whole table when you want to read
a way back from it: the walk needs the rows that the two-row version has thrown away.

::: note Names you will hear
A run without gaps inside a string is a **substring**, and the problem of this section is the **longest common
substring**. When letters may be left out in between, the result is a **subsequence**. That is a different
question with a different recurrence, and the gym exercise alg71 (Longest Common Subsequence) asks it: the
table is set up in the same way, the rule for a cell is not the same.
:::

## Your turn

::: arrange
Build a function for a walker who collects coins on the way from the top-left to the bottom-right cell of a
grid, in steps to the right or down. It returns the most coins one way can collect. The table has a row and a
column of zeros in front, so no cell needs a special case. Zeros are safe here because the larger neighbour is
taken and no cell holds fewer than 0 coins. Under a `min` they would win where they must not.

```python
def most_coins(grid):
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            dp[r][c] = grid[r - 1][c - 1] + max(dp[r - 1][c], dp[r][c - 1])
    return dp[rows][cols]

print(most_coins([[1, 5, 2], [4, 1, 9], [3, 8, 1]]))
```
:::

::: exercise ldp07 complete
A grid with other moves, so the five answers change: other cells to read, other base cases, another place for
the answer. The table and the loops are written. Fill in the rule for a cell and the answer.
:::

::: exercise ldp08 write
A table for two prefixes on your own, with a twist: think about which pairs of positions the table may
compare.
:::

::: explain
A table for the cheapest way across a grid, in steps to the right or down, has its answer in the bottom-right
cell. A table for the longest run of letters that two words share has its answer in the largest cell, which
can be anywhere. Both tables have rows and columns and are filled in the same order. Why is the answer in
different places?
---
Where the answer is follows from what a cell means, not from the shape of the table. In the grid a cell means
"the cheapest way from the start to this cell", and the crossing has to end in the bottom-right cell, so that
cell is the question itself. For the two words a cell means "the longest run that ends exactly at these two
letters", which is a narrower question than the one asked. The longest shared run may end at any pair of
letters, so every cell is a candidate and the largest one wins.
:::

## How to recognise it

- **A grid, and moves that never come back**: only to the right and down, or only downwards. The question is
  about the best way or about the number of ways. A cell of the table stands for a cell of the grid, it reads
  the cells a move can come from, and the edges, where one of those cells is missing, are the base cases.
- **Two sequences**, most often two strings, and a question about what they share or how one relates to the
  other. A cell stands for a pair of prefixes, and row 0 and column 0 stand for the empty prefix.

In both, a subproblem is named by two positions, and the table has a row for the one and a column for the
other.

It does not apply when the moves can come back. If the walker may also step up and to the left, a cell can be
reached again after it was left, and no order of filling has "the cells before it" finished. That is a search
on a graph, the subject of the graph lessons. And a fill remains the right tool when the question is only
whether a cell can be reached.

Next, in the gym: alg73 (Unique Paths with Obstacles) is a table over a grid with steps to the right and down.
alg71 (Longest Common Subsequence) is a table over two strings with a row and a column for the empty prefix.
Answer the five questions for each before you write a loop.
