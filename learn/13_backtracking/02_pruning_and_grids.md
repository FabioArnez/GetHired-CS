+++
id = "back2"
title = "Backtracking with pruning, and on a grid"
minutes = 45
tier = "core"
requires = ["back1", "graph2"]
leads_to = ["alg64", "alg65"]
summary = "Check a choice before the search goes down, undo every piece of state with the path, and search a grid for a path with mark and unmark."
+++

**After this lesson you can** make a backtracking search check a choice before it goes down, so that a branch
without results is never built, keep sets and marks in step with the path, and search a grid for a path that
uses no cell twice.

## Start with a guess

Try this first. A wrong guess is fine: the point is to see how much a search builds before it looks.

::: predict
Stones lie in a river at the positions 0, 3, 4, 7 and 9. A frog crosses from the first stone to the last and
never hops backwards. `extend` builds every route: every choice of stones in between. Only when a route is
complete does the program test it: the route is kept if its longest hop is at most 4. Work out the two numbers
this program prints.

```python
stones = [0, 3, 4, 7, 9]
built = []
kept = []

def longest_hop(route):
    return max(route[k + 1] - route[k] for k in range(len(route) - 1))

def extend(i, path):
    if i == len(stones) - 1:
        built.append(path[:])
        if longest_hop(path) <= 4:
            kept.append(path[:])
        return
    for j in range(i + 1, len(stones)):
        path.append(stones[j])
        extend(j, path)
        path.pop()

extend(0, [0])
print(len(built), len(kept))
```

It prints `8 3`. Each of the three stones in between is on the route or not, which makes 2 × 2 × 2 = 8 routes.
Three of them pass the test: 0, 3, 7, 9 and 0, 4, 7, 9 and 0, 3, 4, 7, 9. The other five contain a hop that
is too long. Take the routes that begin with the hop from 0 to 7: that hop is 7 long, so nothing that comes
after it can save the route, and still the search builds it to the end before it looks.
:::

## Check before you go down

With five stones the waste is small. It doubles with every stone: for 18 stones the search above builds
65 536 routes, however far the frog can hop.

Cutting a branch off the tree of choices before the search goes down it is called **pruning**, the word you
met with the rucksack in the lesson on recursion that branches. It puts a fourth step in front of the three
steps of the last lesson.

1. **Check.** Can the path still become a result if this choice is made? If not, do not make it.
2. **Choose.** Add the choice to the path.
3. **Explore.** Make the recursive call.
4. **Undo.** Take the choice back.

```python
def routes(stones, reach):
    result = []
    path = [stones[0]]                           # every route starts on the first stone

    def extend(i):                               # the frog sits on stones[i]
        if i == len(stones) - 1:                 # the last stone: a finished route
            result.append(path[:])
            return
        for j in range(i + 1, len(stones)):
            if stones[j] - stones[i] > reach:    # check: this stone is too far,
                break                            #   and so is every stone after it
            path.append(stones[j])               # choose
            extend(j)                            # explore
            path.pop()                           # undo

    extend(0)
    return result
```

The base case tests nothing any more. A path that arrives on the last stone is made of hops that passed the
check, so it is a result. For the five stones and a reach of 4:

| search | calls of `extend` | routes built to the end | routes kept |
|---|---|---|---|
| test at the end | 16 | 8 | 3 |
| check before every hop | 10 | 3 | 3 |

Run both on 18 stones. Then change `REACH` to 6: the first count stays where it is, because that search never
looks at the reach before a route is complete.

```python run
stones = [0, 2, 3, 5, 8, 9, 11, 14, 15, 17, 20, 21, 23, 26, 27, 29, 32, 33]
REACH = 3
calls = {"test at the end": 0, "check before every hop": 0}

def longest_hop(route):
    return max(route[k + 1] - route[k] for k in range(len(route) - 1))

def extend_late(i, path, result):
    calls["test at the end"] += 1
    if i == len(stones) - 1:
        if longest_hop(path) <= REACH:              # the test comes when the route is complete
            result.append(path[:])
        return
    for j in range(i + 1, len(stones)):
        path.append(stones[j])
        extend_late(j, path, result)
        path.pop()

def extend_early(i, path, result):
    calls["check before every hop"] += 1
    if i == len(stones) - 1:
        result.append(path[:])
        return
    for j in range(i + 1, len(stones)):
        if stones[j] - stones[i] > REACH:           # check
            break
        path.append(stones[j])                      # choose
        extend_early(j, path, result)               # explore
        path.pop()                                  # undo

late, early = [], []
extend_late(0, [0], late)
extend_early(0, [0], early)
print(len(late), "routes and", len(early), "routes, the same ones:", late == early)
for name, count in calls.items():
    print(f"{name}: {count} calls")
```

Both find the same 48 routes: one in 131 072 calls, the other in 283.

### Sorted candidates: the first one that is too large ends the loop

Look at the word after the check: `break`, not `continue`. The stones are in rising order and the loop offers
them from the nearest to the furthest. If `stones[j]` is too far, every later stone is further still, so the
loop has nothing left to offer and may stop. That argument needs the order. In a list that is not sorted a
later candidate may be smaller, and then only `continue` is right. So when a check says "too large", sort the
candidates first, if the problem allows it, and let the first failure end the loop.

::: quiz
A backtracking search tries its candidates in a loop and checks each one before it goes down. In which case
may a failed check leave the loop with `break`, because no later candidate can pass?

- [ ] The seats of a row are tried from left to right, and the seat is already taken :: A taken seat says nothing about the seats to its right: the next one may be free. This check can only skip one candidate.
- [x] Prices are tried from the lowest to the highest, and the price is more than the money that is left :: Right. Every later price is at least as high, so it fails the same check. The order of the candidates is what turns one failure into the end of the loop.
- [ ] Prices are tried in the order of the input, which is not sorted, and the price is more than the money that is left :: A later price may be lower and fit. Without an order, one failure tells you about one candidate only.
- [ ] In every case: a failed check means that the call is a dead end :: The check failed for one choice. A dead end is a call in which every choice fails, and the loop has to try them to know.
:::

## State that must be undone: the queens puzzle

So far a check looked at the last item of the path. Often a choice has to agree with all the earlier choices.
Then the search keeps extra state that answers the check in one step, and that state is chosen and undone
together with the path.

A worked example. *Place n queens on a board of n rows and n columns so that no two attack each other. A queen
attacks along its row, its column and both of its diagonals. List every way to do it.*

Every row must hold exactly one queen, so let level `r` of the tree decide the column of the queen in row
`r`. The path is a list of columns: `path[r]` is the column of the queen in row `r`. Two queens in different
rows attack each other when they share a column or a diagonal. The diagonals have names that can be computed:

```text
       r - c                          r + c

       c = 0   1   2   3              c = 0   1   2   3
r = 0      0  -1  -2  -3       r = 0      0   1   2   3
r = 1      1   0  -1  -2       r = 1      1   2   3   4
r = 2      2   1   0  -1       r = 2      2   3   4   5
r = 3      3   2   1   0       r = 3      3   4   5   6
```

Along a diagonal that runs down to the right, `r - c` is the same on every square. Along a diagonal that runs
up to the right, `r + c` is the same. So three sets say everything about the queens that stand: the columns in
use, the `r - c` values in use and the `r + c` values in use.

```python
def queens(n):
    result = []
    path = []                                 # path[r]: the column of the queen in row r
    cols, down, up = set(), set(), set()      # columns and diagonals that are taken

    def place(r):
        if r == n:
            result.append(path[:])
            return
        for c in range(n):
            if c in cols or r - c in down or r + c in up:    # check
                continue
            path.append(c)                                   # choose: four changes
            cols.add(c)
            down.add(r - c)
            up.add(r + c)
            place(r + 1)                                     # explore
            up.remove(r + c)                                 # undo: all four
            down.remove(r - c)
            cols.remove(c)
            path.pop()

    place(0)
    return result
```

`queens(4)` returns `[[1, 3, 0, 2], [2, 0, 3, 1]]`. The check says `continue` here: an attacked square says
nothing about the next square in the row. If one of the four undo lines is missing, a column or a diagonal
stays taken by a queen that is no longer on the board, and the search loses solutions without any error.

::: predict
`attacks` tells whether two queens on the squares `a` and `b`, each a pair `(row, column)`, attack each other.
What does this program print?

```python
def attacks(a, b):
    (r1, c1), (r2, c2) = a, b
    return r1 == r2 or c1 == c2 or r1 - c1 == r2 - c2 or r1 + c1 == r2 + c2

print(attacks((0, 1), (2, 3)), attacks((0, 3), (3, 0)), attacks((1, 0), (3, 1)))
```

It prints `True True False`. The squares (0, 1) and (2, 3) both have `r - c` = −1: one diagonal that runs down
to the right. The squares (0, 3) and (3, 0) both have `r + c` = 3: one diagonal that runs up to the right. The
squares (1, 0) and (3, 1) share nothing: the rows are 1 and 3, the columns 0 and 1, `r - c` is 1 and 2, and
`r + c` is 1 and 4. They look close, but from (1, 0) a diagonal reaches (3, 2), not (3, 1).
:::

Now do the search for four queens by hand. The board shows `Q` where a queen stands.

::: hand show=board grid=board
The board has four rows and four columns, all empty. Place four queens so that no two share a row, a column
or a diagonal, the way a backtracking search does it. Work down the rows, starting with row 0. In each row try
the columns from left to right, and put the queen on the first square that no queen above it attacks. When a
row has no such square, go back to the row above: take its queen off and move it to the next square further
right that is not attacked. If there is none, go back one more row. Click every square on which the search
puts a queen, in order, including the queens that are taken off again later. After a click the board shows
the queens that still stand when the search is ready to place its next queen, so a queen that leads nowhere
is gone again at once. Press Done when four queens stand.

```python
n = 4
board = [["."] * n for _ in range(n)]
cols, down, up = set(), set(), set()

def place(r):
    if r == n:
        return True
    for c in range(n):
        if c in cols or r - c in down or r + c in up:
            continue
        cols.add(c)
        down.add(r - c)
        up.add(r + c)
        board[r][c] = "Q"  #! pick board[r][c]
        if place(r + 1):
            return True
        board[r][c] = "."
        cols.remove(c)
        down.remove(r - c)
        up.remove(r + c)
    return False

place(0)
```

Eight queens were put down for four that stand. With the first queen in the corner, row 2 or row 3 had no free
square whatever row 1 did, so the search went all the way back and moved the first queen. It never put a queen
on an attacked square: a search that fills the board first and tests afterwards would have 256 boards to look
at.
:::

::: note When one result is enough
Some problems ask for one solution, or only whether one exists. The search of the board above stopped at the
first: its function returns `True` when a path is complete, and a call that gets `True` back from the call
below returns `True` at once, without trying its other choices. A search for all results has no such way out
and always walks its whole tree.
:::

## A path on a grid: mark, explore, unmark

A reminder from the lesson "Grids are graphs: flood fill": a cell is a pair `(r, c)`, its neighbours come
from a table of four directions, and a neighbour counts only if it lies inside the grid. A flood fill puts
every cell it reaches into a set `seen` and never takes one out.

A worked example. *`grid` is a list of strings in which `"#"` is a wall. Count the routes from the top-left
cell to the bottom-right cell, neither of which is a wall, that move one cell up, down, left or right at a
time and never use a cell twice.*

Here the path of the search is a route, and what the check needs is the set of cells on that route. Stepping
on a cell is a choice, so it follows the same four steps: **check** the neighbour, **mark** the cell you step
on (choose), **explore** from there, and **unmark** it when you step back (undo).

```python
def count_routes(grid):
    rows, cols = len(grid), len(grid[0])
    goal = (rows - 1, cols - 1)
    on_path = set()                                     # the cells of the route so far

    def walk(r, c):
        if (r, c) == goal:
            return 1                                    # one finished route
        on_path.add((r, c))                             # mark
        count = 0
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#"
                    and (nr, nc) not in on_path):       # check
                count += walk(nr, nc)                   # explore
        on_path.remove((r, c))                          # unmark
        return count

    return walk(0, 0)
```

Step through it on the smallest grid that has two routes. The filled cells are the cells in `on_path`.

::: trace grid=grid shade=grid[on_path] cell=grid[r][c] hide=dr,dc,goal
Watch the filled cells: at every moment they are the route from the start to the cell where the search stands.
The view asks how many cells are marked after each mark, and what each call returns.

```python
grid = ["..", ".."]
goal = (1, 1)
on_path = set()

def walk(r, c):
    if (r, c) == goal:
        return 1
    on_path.add((r, c))  #? len(on_path)
    count = 0
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nr, nc = r + dr, c + dc
        if (0 <= nr < 2 and 0 <= nc < 2 and grid[nr][nc] != "#"
                and (nr, nc) not in on_path):
            count += walk(nr, nc)
    on_path.remove((r, c))
    return count  #? count

print(walk(0, 0))
```

The third mark made two marked cells, not three: the cell below the start had been unmarked when the search
stepped back from it. The marks never pile up. They grow and shrink with the route, exactly as `path` did in
the last lesson.
:::

### Why unmark, when a flood fill never does

On the grid of the trace the two routes share no cell but the corners, so the unmarking looked like tidiness.
This grid shows that it is needed:

```text
S . #        route 1:  S, down, right, right to G
. . G        route 2:  S, right, down, right to G
```

Both routes pass through the cell to the left of G, and the search tries the directions in the order of the
table: down, up, right, left. It finds route 1 first. On the way it also steps up from the cell left of G, into
the cell right of S, finds a dead end there and comes back. Without the line `on_path.remove((r, c))` these
cells would stay marked, the step from S to the right would be refused, and the function would return 1.

The two searches mark for different reasons, because they answer different questions.

| | flood fill | search for a path |
|---|---|---|
| the question | which cells can be reached? | which routes are there, or which is the best? |
| a mark means | "reached at some time" | "on the route I am building now" |
| a mark is removed | never | when the search steps back off the cell |
| a cell is handled | once | once for every route that comes through it |
| cost | O(rows × cols) | exponential in the worst case |

A cell that one route used may be needed by another route, in another order. A cell that a flood fill reached
is reached, and reaching it again changes nothing.

## What it costs

A check cuts the branches that the input lets it cut. How many that is depends on the input, and in the worst
case few can be cut. The routes of the worked example on a grid without walls:

| grid | 2 × 2 | 3 × 3 | 4 × 4 | 5 × 5 |
|---|---|---|---|---|
| routes from corner to corner | 2 | 12 | 184 | 8 512 |

The queens are similar. For n = 8 the search above makes 2 057 calls, where filling the board first and testing
afterwards would look at 8⁸ = 16 777 216 boards. For n = 10 it is 35 539 calls, and the count goes on growing
by a factor of about four or five with every row. So say both things in an interview: "exponential in the
worst case, and the checks keep the tree far smaller than that on inputs of this size". Pruning changes what
is practical. It does not change the worst case.

::: quiz
The n queens puzzle asks for n queens on a board of n rows and n columns, no two in one row, column or
diagonal. A search places the queens row by row and checks every square against the queens above before it
goes down. For n = 8 it makes about 2 000 calls, where a search that tests only complete boards looks at more
than 16 million. What does that say about the cost of the search with the check as n grows?

- [ ] It is polynomial now, about n³ calls: the check removed the exponential part :: 2 000 calls for n = 8 looks tame. For n = 10 it is about 35 000 and for n = 12 about 860 000. Is that the growth of a polynomial?
- [ ] The check costs time in every call, so for large n the search without it is faster :: The check is three lookups in sets. Each failed check saves a whole subtree of calls, which is worth far more than it costs.
- [x] Still exponential: what the check leaves over goes on multiplying with every row :: Right. The check cuts only the branches that cannot be completed. Pruning made n = 8 instant and n = 12 comfortable: it moved the wall, and the wall is still there.
- [ ] A check can also cut a branch that holds a solution, so the count of calls says little :: A check that is written correctly refuses only choices that can never be completed. Every solution is still found: `queens(8)` returns all 92.
:::

## Your turn

::: arrange
The same mark, explore, unmark on a graph that is not a grid: count the routes from A to D that use no node
twice. `adj` gives the neighbours of every node. The line with `sum` adds up the routes that go on through
each neighbour that is not on the path.

```python
def routes(node, on_path):
    if node == "D":
        return 1
    on_path.add(node)
    count = sum(routes(nb, on_path) for nb in adj[node] if nb not in on_path)
    on_path.remove(node)
    return count

adj = {"A": ["B", "C"], "B": ["A", "C", "D"], "C": ["A", "B", "D"], "D": ["B", "C"]}
print(routes("A", set()))
```
:::

::: exercise lback03 complete
A search over sums. Choose, explore and undo are written for you. Fill in the two checks, and decide for each
whether a failure skips one candidate or ends the loop.
:::

::: exercise lback04 write
Now a search on a grid on your own. Decide first what a call of your function promises, and where a walk may
start and stop.
:::

::: explain
A flood fill marks every cell it reaches and never removes a mark. A search that counts the routes through a
grid which use no cell twice removes the mark of a cell when it steps back off it. Why is each rule right for
its own search, and what goes wrong if the two searches swap rules?
---
A flood fill asks which cells can be reached. Once a cell is reached, reaching it again adds nothing, so the
mark stays and every cell is handled once. The route search asks about whole routes, and its mark means "on
the route I am building now": when the search steps back, the cell is no longer on the route, and another route
may need it. A route search that never unmarks loses routes: every cell that an earlier attempt stepped on
stays blocked, also for the routes that need it. A flood fill that removed its marks would lose the set it is
asked for, and it would walk into the same cells again and again, along every path that leads to them.
:::

## How to recognise it

Reach for the check when a problem asks for every result, or for one, under rules that tie the choices
together: "no two in the same row or column", "must add up to", "at most", "each one different from its
neighbours". Ask after every choice: can this path still be completed? If the answer needs all the earlier
choices, keep it ready in a set or in counts, and undo that state with the path. If the candidates can be
sorted and the check says "too large", the first failure ends the loop.

Reach for mark and unmark when the problem is about a path through a grid or a graph that may not use a cell
twice: "the longest walk", "a route that visits every cell", "can this be traced without crossing itself".

It is the wrong tool when the question is only what can be reached, or how many cells a region has: that is a
flood fill, one pass in which the marks stay. For the fewest steps to a goal, a breadth-first search finds the
answer without trying every route. Both are far cheaper, so ask first whether the route itself matters. And
when every move goes right or down, no route can come back to a cell, so there is nothing to mark: such routes
are counted with a table, in the module on dynamic programming.

Next, in the gym: alg64 (Combination Sum) is a search over sums in which the check does most of the work, and
alg65 (Word Search) looks for a path on a grid of letters.
