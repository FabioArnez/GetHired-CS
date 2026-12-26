+++
id = "graph2"
title = "Grids are graphs: flood fill"
minutes = 45
tier = "core"
requires = ["graph1"]
leads_to = ["alg54", "alg87", "py10"]
summary = "Walk a grid as a graph whose nodes are cells: fill a region from one cell, or from the whole edge at once."
+++

**After this lesson you can** treat a grid as a graph whose nodes are its cells, fill the region that contains
a cell with a stack and a `seen` set, and answer a question about the edge of a grid with a single fill.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A robot stands on the cell marked `S` of this map. `.` is open floor and `#` is wall. The robot moves one cell
up, down, left or right at a time: never diagonally, never onto a wall, never off the map. On how many cells
can it stand, the cell `S` included?

```text
    . . # . #
    . # . # #
    S # # # .
    # . # # .
```

- [ ] 9 :: That is the number of open cells on the whole map. Some of them lie behind walls: try to walk from S to the two cells at the right-hand edge.
- [ ] 7 :: You let the robot slip round corners, for example from the top row down to the open cell in the middle of the second row. A diagonal step is not allowed: two cells are neighbours only when they share a side.
- [x] 4 :: Right: S, the two cells above it, and the cell to the right of the topmost one. Every other open cell lies behind a wall or touches this group only at a corner.
- [ ] 3 :: Count the cell S as well: the robot is standing on it.
:::

## A grid is a graph that nobody wrote down

Read the map as a graph. Every open cell is a node. Two open cells are neighbours when they share a side: one
lies directly above, below, left or right of the other. The robot's question, "which cells can I get to?", is
then the question of the last lesson: which nodes can be reached from this one? The walk with a stack and a
`seen` set answers it.

One thing is different. Nobody hands you an adjacency list, and you do not build one. The neighbours of a cell
can be worked out from its position whenever they are needed, so the grid itself is all the storage the graph
needs.

In Python a grid is a list of rows, and here each row is a string:

```python
grid = ["..#.#",
        ".#.##",
        ".###.",
        "#.##."]
```

`grid[r][c]` is the cell in row `r` and column `c`: **the row comes first**, and rows are counted from the top.
The robot's cell S is row 2, column 0. A cell is named by the pair `(r, c)`, a tuple, so cells can be put into
a set.

## The neighbours of a cell: four small steps

Writing out "the cell above, the cell below, the cell to the left, the cell to the right" as four separate
pieces of code invites mistakes. A **direction table** says it once: a list of four pairs, each saying how the
row and the column change for one step.

```python
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]      # down, up, right, left
```

Down is `+1` in the row, because rows are counted from the top. For the cell `(r, c)`, a loop over the table
visits its four neighbours, and each one has to pass three tests before the walk may use it:

1. **Step.** `nr, nc = r + dr, c + dc` is the cell one step away in the direction `(dr, dc)`.
2. **Inside?** `0 <= nr < rows and 0 <= nc < cols`. A cell at the edge has neighbours that do not exist.
3. **Open?** `grid[nr][nc] == "."`. A wall is not a node of the graph.
4. **New?** `(nr, nc) not in seen`. If so, mark it and put it on the stack, as in the last lesson.

The test "inside?" must come before the grid is read. The next question shows what happens otherwise.

::: predict
The cell `(r, c)` is the top left corner of this grid, so it has no neighbour above it and none to its left.
What does the program print? There are two lines.

```python
grid = ["ab",
        "cd",
        "ef"]
r, c = 0, 0
print(grid[r - 1][c], grid[r][c - 1])
try:
    print(grid[r + 3][c])
except IndexError:
    print("IndexError")
```

`r - 1` is -1, and a negative index does not mean "outside": it counts from the end. So `grid[-1]` is the last
row and `grid[0][-1]` is the last cell of the first row, and the program reads `e` and `b` without any
complaint. A fill without a bounds test would leak out through the top of a grid and come back in at the
bottom. Only an index that is too large raises `IndexError`. So test the position first, and read the grid
only when the position is inside.
:::

## Flood fill from one cell

Here is the whole walk. It is the walk of the last lesson line for line, except that `for nb in adj[node]` has
become steps 1 to 3, which work the neighbours out on the spot.

```python
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]            # down, up, right, left

def region(grid, r, c):
    rows, cols = len(grid), len(grid[0])
    seen = {(r, c)}                                    # start: marked, and on the stack
    stack = [(r, c)]
    while stack:
        r, c = stack.pop()                             # take a cell
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc                    # 1. step
            if (0 <= nr < rows and 0 <= nc < cols      # 2. inside?
                    and grid[nr][nc] == "."            # 3. open?
                    and (nr, nc) not in seen):         # 4. new?
                seen.add((nr, nc))                     #    mark it
                stack.append((nr, nc))                 #    and put it on the stack
    return seen
```

`and` stops at the first test that fails. So for a position outside the grid, test 2 fails and
`grid[nr][nc]` is never read.

On the robot's map, from S at `(2, 0)`, one row per cell taken:

| cell taken | down | up | right | left | stack afterwards |
|---|---|---|---|---|---|
| (2, 0) | (3, 0) wall | (1, 0) **new** | (2, 1) wall | (2, -1) outside | (1, 0) |
| (1, 0) | (2, 0) seen | (0, 0) **new** | (1, 1) wall | (1, -1) outside | (0, 0) |
| (0, 0) | (1, 0) seen | (-1, 0) outside | (0, 1) **new** | (0, -1) outside | (0, 1) |
| (0, 1) | (1, 1) wall | (-1, 1) outside | (0, 2) wall | (0, 0) seen | empty |

`seen` ends with four cells, the answer to the opening question. Spreading from one cell to everything that is
connected to it is called a **flood fill**: the marking runs like water from the start cell into every cell it
can get to. The paint-bucket tool of a drawing program is a flood fill.

Step through it on a smaller grid. Filled cells are in `seen`, outlined cells wait on the stack. The cell
`(r, c)` that was taken is ringed, and the neighbour `(nr, nc)` gets a dashed ring whenever it lies inside the
grid.

::: trace grid=grid shade=grid[seen,stack] cell=grid[r][c] hide=rows,cols
Each cell that is taken looks in four directions. Watch why a neighbour is turned away: it is outside, it is a
wall, or it is in `seen` already.

```python
grid = ["..#",
        ".#.",
        "#.."]
rows, cols = 3, 3
seen = {(0, 0)}
stack = [(0, 0)]
while stack:
    r, c = stack.pop()  #? (r, c)
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nr, nc = r + dr, c + dc  #? (nr, nc)
        if (0 <= nr < rows and 0 <= nc < cols
                and grid[nr][nc] == "."
                and (nr, nc) not in seen):
            seen.add((nr, nc))
            stack.append((nr, nc))
print(len(seen))
```

The fill ended after three cells. The three open cells at the bottom right were never reached: they meet the
region at corners only, and a diagonal is not a step. The cell (0, 1) was taken before (1, 0) because it was
put on the stack later. And the positions with a -1 in them were turned away by the bounds test before the
grid was read.
:::

Now fill a region yourself.

::: hand show=grid grid=grid shade=grid[taken,waiting]
Fill the region that contains the cell in row 2, column 2, with a stack. That cell is marked and put on the
stack. Then, again and again: take the cell that was put on the stack last, and look at its four neighbours in
the order down, up, right, left; a neighbour that is inside the grid, open (`.`) and not marked yet is marked
and put on the stack. Click the cells in the order in which they are taken off the stack, starting with row 2,
column 2. Filled cells have been taken, outlined cells are waiting on the stack. Press Done when the stack is
empty.

```python
grid = ["##.#.",
        ".#.##",
        "....#",
        "##.#."]
rows, cols = 4, 5
seen = {(2, 2)}
waiting = [(2, 2)]
taken = []
while waiting:
    r, c = waiting[-1]
    waiting.pop()  #! pick grid[r][c]
    taken.append((r, c))
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "." and (nr, nc) not in seen:
            seen.add((nr, nc))
            waiting.append((nr, nc))
```

The start cell put all four of its neighbours on the stack, and the left one, added last, was taken first. The
walk then followed that arm to its end before it came back for the cell on the right, then for the arm going
up, and last of all for the cell below the start, which had waited since the first round. The two open cells
at the right-hand edge were never marked: no open path leads to them.
:::

## Marking in the grid itself

The `seen` set costs memory: up to one pair for every cell. When the rows are lists, there is another place to
keep the marks: the grid. A cell that has been reached is overwritten with a different character, and from
then on the test "open?" fails for it. One test does the work of two.

::: predict
`flood` pours water (`~`) onto the cell in row `r`, column `c` of a yard and lets it spread up, down, left and
right over open ground (`.`). Walls are `#`. The function has no `seen` set: it writes into the grid. What does
the program print? There are three lines.

```python
def flood(grid, r, c):
    grid[r][c] = "~"
    stack = [(r, c)]
    while stack:
        r, c = stack.pop()
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == ".":
                grid[nr][nc] = "~"
                stack.append((nr, nc))

yard = [list(".#."), list("..#"), list("#..")]
flood(yard, 0, 0)
for row in yard:
    print("".join(row))
```

The water runs from (0, 0) down to (1, 0), right to (1, 1), down to (2, 1) and right to (2, 2). The open cell
(0, 2) stays dry: it touches the water only at a corner. Two things to notice. A flooded cell is no longer
`"."`, so the test `grid[nr][nc] == "."` keeps the walk from coming back to it, and no set is needed. And
`flood` returns nothing, yet `yard` has changed: the function wrote into the caller's own rows.
:::

Each way of marking has its price:

| | a separate `seen` set | marks written into the grid |
|---|---|---|
| extra memory | up to rows × cols pairs | none besides the stack |
| the caller's grid | untouched | changed |
| rows may be | strings or lists | lists only: a string cannot be changed |
| each test | hashes a pair | reads one cell |

If the caller still needs the grid, make a copy first with `[list(row) for row in grid]` and fill the copy.
That costs the memory you were saving, but keeps the code short. In an interview, ask before you write:
"may I change the grid?"

## The recursive form, and why it breaks on large grids

As in the last lesson, the fill can be written as a function that calls itself for every new neighbour:

```python run
def fill(grid, r, c, seen):
    seen.add((r, c))                                   # mark the cell on arrival
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nr, nc = r + dr, c + dc
        if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                and grid[nr][nc] == "." and (nr, nc) not in seen):
            fill(grid, nr, nc, seen)                   # the calls that wait are the stack

for size in (5, 20, 40):
    grid = ["." * size for _ in range(size)]           # no walls at all
    seen = set()
    try:
        fill(grid, 0, 0, seen)
        print(f"{size} x {size}: filled all {len(seen)} cells")
    except RecursionError:
        print(f"{size} x {size}: RecursionError after {len(seen)} cells")
```

Run it. The grid of 40 by 40 cells fails, and that is a small grid. On open ground this fill runs down the
first column, up the second, down the third, and every one of those cells is reached by a call made from
inside the call for the cell before it. Nothing returns until the last cell is marked, so the calls that wait
are as many as the cells: 1 600 here, and Python stops at about 1 000. Change `40` to `25` and it gets through.

So the recursive form is fine for a board of 8 by 8 cells and wrong for an image or a map. Grids in interview
problems often have 200 or 300 rows and columns: use the loop with a stack of your own.

::: quiz
A grid has 300 rows and 300 columns, and every cell is open. A flood fill written as a recursive function,
which calls itself for every neighbour that is inside, open and not yet marked, starts in a corner. What
happens in Python?

- [ ] It works: a cell has four neighbours, so at most four calls wait at any time :: Four is how many calls one call can make, one after the other. The calls that wait are the cells on the path from the start to the current cell, and that path winds through the grid.
- [ ] It works, but takes about 90 000² steps because of the recursion :: Every cell is still marked once, so the time stays near 4 × 90 000 tests. The trouble with the recursion is its depth, not its time.
- [x] It stops with `RecursionError`: far more than 1 000 calls wait inside each other :: Right. On open ground the fill reaches each cell from inside the call for the cell before it, so the depth grows to the size of the region: up to 90 000 here.
- [ ] It never ends, because a recursion has no stack that could run empty :: Every call marks a cell that was not marked before, and there are only 90 000 cells, so it has to end. It ends badly, for another reason.
:::

## What a fill costs

- **Time: O(rows × cols).** A cell is marked when it is put on the stack, so it gets there once and is taken
  once. Each cell that is taken makes four tests. That is at most 4 × rows × cols tests. In the words of the
  last lesson: V is the number of cells and every cell has at most four edges, so O(V + E) is O(rows × cols).
- **Space: O(rows × cols)** in the worst case, for the `seen` set and for the stack.

### Eight directions

Some problems let a step go diagonally as well. Then only the table changes: it gets four more pairs.

```python
DIRS8 = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
```

With this table the robot of the opening question would reach 7 cells where it reached 4. The walk, the tests
and the cost stay as they are. Read the problem statement for the word "diagonally" before you write the
table.

## Start where the answer is already known

A walled town is drawn as a grid. A flood comes from outside: the water gets in at every open cell on the edge
of the map and spreads up, down, left and right. **Which open cells stay dry?**

```text
    the town                 after the flood

    # # . # # #              # # ~ # # #
    # . . # . #              # ~ ~ # . #
    # # # # . #              # # # # . #
    # . # . . #              # ~ # . . #
    # . # # # #              # ~ # # # #
```

The slow plan asks every open cell "can you get to the edge?" and answers each question with a fill of its
own. A dry hall of 1 000 cells is then walked 1 000 times, once from each of its cells. On a large map that
is up to (rows × cols)² steps.

The quick plan turns the question round. For some cells the answer is known before any walk starts: an open
cell on the edge gets wet for certain. And a step between two open cells can be walked in both directions, so
"this cell can get to the edge" says the same as "the edge can get to this cell". So let the water do the
work. Mark **every** open cell on the edge and put them all on the stack before the loop begins. Then run the
ordinary fill, once. The loop does not care whether the stack starts with one cell or with fifty. When it
ends, the marked cells are the wet ones, and every open cell without a mark stays dry: O(rows × cols) for the
whole map.

This is a habit worth keeping. When a question is asked about every cell ("which cells can reach X?"), look
for the cells where the answer is certain, and start one walk from all of them.

::: quiz
Water gets into this map at every open cell (`.`) on its edge and spreads up, down, left and right over open
cells, never diagonally and never through walls (`#`). How many open cells stay dry?

```text
    # # # # . #
    # . . . # #
    # . # # # #
    # # . . . .
    # # # . # #
```

- [ ] 0 :: Look at the room of four cells at the top left. Each of its neighbours is a wall or belongs to the room, and the opening in the top row touches it only at a corner.
- [x] 4 :: Right: the room at the top left. The water comes in at three edge cells. One of them is a dead end, and the other two share the corridor in the fourth row.
- [ ] 6 :: That is the number of cells that get wet. The question asks for the open cells that stay dry.
- [ ] 7 :: You counted only the three cells on the edge as wet. The water spreads on from them: follow it from the right-hand edge along the fourth row.
:::

::: note Coming from Java or C++
Two habits to adjust. `grid[-1]` does not throw: it is the last row, so a missing bounds test gives wrong
answers, not an exception. And where you would keep a `boolean[][] visited`, Python offers the set of `(r, c)`
tuples used here, with no need to pack a cell into one number such as `r * cols + c`. A grid of flags,
`[[False] * cols for _ in range(rows)]`, works too and is a little faster than a set.
:::

## Your turn

::: arrange
Build a recursive fill that marks in the grid: `paint` writes `~` into the cell at row `r`, column `c` and into
every open cell (`.`) connected to it, and returns how many cells it painted.

```python
def paint(grid, r, c):
    grid[r][c] = "~"
    painted = 1
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == ".":
            painted += paint(grid, nr, nc)
    return painted

print(paint([list("..#"), list(".#."), list("#..")], 0, 0))
```
:::

::: exercise lgraph03 complete
A fill from one cell, on a map with two kinds of open cell. Fill in what happens to a cell when it is taken,
and the three tests on a neighbour.
:::

::: exercise lgraph04 write
Now a whole solution on your own. Before you write the loop, decide which cells go on the stack at the start.
:::

::: explain
To find the open cells of a grid that are connected to its edge, one plan runs a fill from every open cell and
looks whether that fill gets to the edge. Another plan runs a single fill that starts from all the open edge
cells at once. Why do the two plans find the same cells, and what does each cost?
---
A step between two open cells can be walked in both directions, so "this cell can get to the edge" and "this
cell can be reached from the edge" are true for the same cells. The first plan repeats the same walk again and
again: up to rows × cols fills, each over up to rows × cols cells, which is O((rows × cols)²). The second plan
marks every cell at most once, because all its starting cells share one `seen` set: O(rows × cols).
:::

## How to recognise it

The input is a grid: a map, a board, an image, a floor plan. The question is about cells that hang together:
"region", "area", "room", "island", "connected", "enclosed", "spreads to its neighbours". Then a cell is a
node, the direction table gives its neighbours, and the walk of the last lesson fills a region. If the
question is about one cell, start the fill there. If it is about the edge of the grid or about some other
set of special cells ("which cells can reach an exit?"), start one fill from all of those cells.

A fill tells you **which** cells can be reached. It does not tell you how many moves the shortest way takes:
a stack wanders. For "the fewest moves" the same grid is walked with a queue, in the lesson on breadth-first
search.

Next, in the gym: py10 (Grid Helpers) drills the direction table and the bounds test as small functions,
alg54 (Number of Islands) asks a question about all the regions of a grid, which takes more than one fill, and
alg87 (Pacific Atlantic Water Flow) is a problem in which it pays to start where the answer is already known.
