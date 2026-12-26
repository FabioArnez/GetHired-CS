+++
id = "dp3"
title = "Every earlier position: best ending here, and splitting a sequence"
minutes = 45
tier = "core"
requires = ["dp1"]
leads_to = ["alg70", "alg72"]
summary = "Fill a table whose cells look back at every earlier cell: the best chain that ends at an item, and the best way to cut a sequence into pieces."
+++

**After this lesson you can** tell when a cell of a table has to look back at every earlier cell, decide what
such a cell must mean, and write the two loops for the two common cases: the best chain that ends at an item,
and the best way to cut a sequence into pieces.

## Start with a guess

Try the question below before you read on. A wrong guess is fine: it shows you what the two loops do.

::: predict
Boxes arrive one after another. Box `i` weighs `weights[i]` and is `heights[i]` high. A box may be put only on a
box that arrived earlier and is heavier. Work out the list this program prints.

```python
def towers(weights, heights):
    best = []
    for i in range(len(weights)):
        top = heights[i]
        for j in range(i):
            if weights[j] > weights[i]:
                top = max(top, best[j] + heights[i])
        best.append(top)
    return best

print(towers([6, 9, 4, 7], [2, 1, 3, 2]))
```

`best[i]` is the height of the tallest tower that has box `i` on top. Box 0 stands alone: 2. Box 1 is heavier
than box 0, so it cannot stand on it: 1. Box 2 is lighter than both: on box 0 it reaches 2 + 3 = 5, on box 1
only 1 + 3 = 4, so 5. Box 3 fits only on box 1: 1 + 2 = 3. A common slip is to let every box stand on the box
before it, which gives `[2, 3, 6, 8]`. Notice where the tallest tower is: 5 stands in cell 2, not in the last
cell.
:::

## When the cell before is not enough

The lesson "From recursion to a table" gave five questions that turn a problem into a table: what does a cell
mean, which earlier cells does it need, where does it start, in which order is it filled, and where is the
answer. In its examples a cell needed a fixed few earlier cells, such as the two before it. Here is a problem
where that fails.

*Boxes arrive on a belt, one after another. Box `i` has a weight and a height. You build one tower from some of
them. A box may be put only on a box that arrived earlier, and only on a heavier one. How high can the tower
get?*

Take five boxes with `weights = [8, 5, 9, 6, 7]` and `heights = [3, 2, 4, 3, 1]`. Three ways to attack it fail:

- **Try every selection.** Each box is either in the tower or not, which is the choose-or-skip recursion of the
  lesson on recursion that branches: 2ⁿ selections, about a million for 20 boxes and far too many for 60.
- **Take what fits.** "Put a box on whenever it is lighter than the top box" takes box 0 and box 1, and then
  nothing fits on the 5: height 5. A tower of height 7 exists.
- **Ask about the first `i` boxes.** Let `tall[i]` be the height of the tallest tower that can be built from the
  first `i` boxes. For the first three boxes that is 5: box 1 on box 0. Now box 3 arrives, with weight 6. May it
  go on that tower? The number 5 does not say which box is on top. And the answer would not help: the top weighs
  5, so box 3 does not fit, yet box 3 fits on box 2 alone (weight 9, height 4) and makes 4 + 3 = 7. The tower
  that grows is not the tallest one so far.

The third attempt fails because its cell forgets the one thing the next box asks about: **what is on top**.

## Shape one: the best chain that ends exactly here

Put that into the meaning of the cell: **`best[i]` is the height of the tallest tower that has box `i` on
top.** Now a later box can look at any earlier cell and knows what it would stand on. The five questions:

1. **What does a cell mean?** `best[i]` is the height of the tallest tower with box `i` on top. Such a tower is
   a **chain**: a selection of items, in their original order, in which every item fits the chosen item before
   it.
2. **Which earlier cells does it need?** Box `i` stands on some earlier, heavier box `j`, on top of the tallest
   tower that ends with `j`: that makes `best[j] + heights[i]`. Any earlier box may be the one, so the
   recurrence, the rule that fills a cell, looks back at **every earlier cell** and keeps the largest result.
3. **Where does it start?** Every box can stand on the floor: `best[i]` starts as `heights[i]`.
4. **In which order is it filled?** From left to right, so that all earlier cells are finished.
5. **Where is the answer?** The tallest tower may have any box on top, so the answer is the **largest cell**.

```python
def tallest_tower(weights, heights):
    n = len(weights)
    best = [0] * n                          # 1. best[i]: the tallest tower with box i on top
    for i in range(n):                      # 4. left to right
        best[i] = heights[i]                # 3. box i on the floor
        for j in range(i):                  # 2. every earlier box j ...
            if weights[j] > weights[i]:     #    ... that may carry box i
                best[i] = max(best[i], best[j] + heights[i])
    return max(best)                        # 5. the largest cell
```

The table for the five boxes, one row per cell:

| `i` | weight | height | earlier boxes that are heavier | `best[i]` |
|---|---|---|---|---|
| 0 | 8 | 3 | none | 3 |
| 1 | 5 | 2 | box 0 (`best` 3) | 3 + 2 = 5 |
| 2 | 9 | 4 | none | 4 |
| 3 | 6 | 3 | box 0 (3), box 2 (4) | 4 + 3 = 7 |
| 4 | 7 | 1 | box 0 (3), box 2 (4) | 4 + 1 = 5 |

The answer is 7, from cell 3: box 3 on box 2. Step through the same loops on five other boxes.

::: trace table=best
Each round of the inner loop looks at one earlier cell of `best`. Watch the mark "read next" walk over all of
them, and see which earlier cell every new value came from.

```python
weights = [5, 8, 3, 6, 4]
heights = [2, 3, 4, 2, 1]
best = [0] * len(weights)
for i in range(len(weights)):
    best[i] = heights[i]
    for j in range(i):
        if weights[j] > weights[i]:
            if best[j] + heights[i] > best[i]:
                best[i] = best[j] + heights[i]  #? best[i]
print(max(best))
```

Cell 1 looked at one earlier cell and cell 4 at all four. The tallest tower, 7, is in cell 2: box 2 on box 1.
The tower that ends with the last box has three boxes (1, 3 and 4) and is only 6 high.
:::

::: quiz
A box may stand only on a box that arrived earlier and is heavier. This function should return the height of
the tallest tower, but `tallest([9, 5, 7], [4, 3, 1])` returns 5 and the tallest tower is 7 high. What is
wrong?

```python
def tallest(weights, heights):
    best = [0] * len(weights)
    for i in range(len(weights)):
        best[i] = heights[i]
        for j in range(i):
            if weights[j] > weights[i]:
                best[i] = max(best[i], best[j] + heights[i])
    return best[-1]
```

- [ ] The inner loop must also look at the boxes after box `i` :: A box can only be put on a box that arrived earlier, so the cells after `i` have nothing to offer. The table is filled correctly: it ends as `[4, 7, 5]`. Look at what is done with it.
- [x] The last cell is the best tower with the last box on top, and the tallest tower need not use that box :: Right. The table is `[4, 7, 5]`: the tower of height 7 ends with box 1, and the last box can only reach 5. The answer is `max(best)`.
- [ ] `best[i]` should start at 0, not at `heights[i]` :: Then a box that fits on no earlier box would have a tower of height 0, although it can stand on the floor. The base case is right as it is.
- [ ] The table must be filled from right to left :: Cell `i` reads the cells before it, so those must be finished first: left to right is the only order that works here.
---
In the tables of the lesson "From recursion to a table" the last cell was the answer, because a cell stood for
"everything up to here". A cell that means "ending exactly here" answers a narrower question, and the price is
one more pass at the end to find the best cell.
:::

**What it costs.** Cell `i` looks at `i` earlier cells, so n boxes need 0 + 1 + ... + (n − 1) = n(n − 1) / 2
looks: **O(n²) time**, and **O(n) space** for the table. That is 499 500 looks for 1000 boxes, which is fine,
and about 5 000 million for 100 000 boxes, which is not. In an interview: "one cell for each item, and each
cell looks back at all earlier ones: O(n²) time, O(n) space".

## Which boxes? Remember where each value came from

The table holds heights, not towers. To get the tower itself, keep a second list: `prev[i]` (for "previous") is
the box directly under box `i` in the tallest tower with `i` on top, or `None` when box `i` stands on the
floor. It is written at the moment `best[i]` improves, and afterwards it is followed from the best cell
backwards.

```python
def boxes_of_tallest_tower(weights, heights):
    n = len(weights)
    best = [0] * n
    prev = [None] * n                       # prev[i]: the box under box i, None for the floor
    for i in range(n):
        best[i] = heights[i]
        for j in range(i):
            if weights[j] > weights[i] and best[j] + heights[i] > best[i]:
                best[i] = best[j] + heights[i]
                prev[i] = j                 # the new value came from cell j
    i = best.index(max(best))               # start at the best cell: the top box
    tower = []
    while i is not None:                    # follow prev down to the floor
        tower.append(i)
        i = prev[i]
    return tower[::-1]                      # turned round: from the floor up
```

For the five boxes above, `best` is `[3, 5, 4, 7, 5]` and `prev` is `[None, 0, None, 2, 2]`. The walk starts at
cell 3, the largest, goes to `prev[3]`, which is 2, and stops there because `prev[2]` is `None`: the tower is
box 2 with box 3 on it. The walk costs at most n steps and the list `prev` another O(n) space.

Now follow such a list yourself.

::: hand show=weights,heights,best,prev,tower
Seven boxes arrived in this order. A box may stand only on an earlier, heavier box. Both lists are filled in
already: `best[i]` is the height of the tallest tower that has box i on top, and `prev[i]` is the box directly
under box i in that tower (None: box i stands on the floor). Click the cells of `best` that belong to the
tallest tower of all, from its top box down to the box on the floor: start at the largest cell of `best`, then
keep going to the cell that `prev` names. `tower` collects the boxes. Press Done when the box on the floor is
clicked.

```python
weights = [9, 4, 6, 5, 8, 3, 7]
heights = [1, 2, 2, 2, 1, 3, 4]
n = len(weights)
best = [0] * n
prev = [None] * n
for i in range(n):
    best[i] = heights[i]
    for j in range(i):
        if weights[j] > weights[i] and best[j] + heights[i] > best[i]:
            best[i] = best[j] + heights[i]
            prev[i] = j
tower = []
i = best.index(max(best))
while i is not None:
    tower.append(i)  #! pick best[i]
    i = prev[i]
```

Four boxes: 5 on 3 on 2 on 0, with heights 3 + 2 + 2 + 1 = 8 and weights 3, 5, 6, 9 from the top down. The walk
never compared weights again: every decision was made while the table was filled, and `prev` kept it.
:::

## Shape two: cutting a sequence into pieces

A second kind of problem has the same two loops and a different cell.

*Parcels stand in a row on a loading dock and must stay in that order. The first van takes the first few
parcels, the next van the parcels after those, and so on. A van takes at most `k` parcels, and its toll is the
weight of its heaviest parcel. What is the smallest total toll?*

With `parcels = [5, 9, 9, 2, 7]` and `k = 2`, filling every van gives the vans (5, 9), (9, 2), (7) and a toll
of 9 + 9 + 7 = 25. The vans (5), (9, 9), (2, 7) pay only 5 + 9 + 7 = 21, because the two heavy parcels share a
van. So "fill every van" is not a method. The five questions are:

1. **What does a cell mean?** `cost[i]` is the smallest total toll for the first `i` parcels. The first so many
   items of a sequence are called a **prefix**. The table has n + 1 cells, for the prefixes of length 0 to n.
2. **Which earlier cells does it need?** Look at the **last van** of the prefix. It takes the last `size`
   parcels, for some size from 1 to `k`, so it begins at parcel `j = i - size`. In front of it stand the first
   `j` parcels, and the best way to load those is `cost[j]`, which is in the table already. Try every size and
   keep the smallest of `cost[j]` plus the toll of the last van.
3. **Where does it start?** `cost[0] = 0`: no parcels, no van, no toll.
4. **In which order is it filled?** From short prefixes to long ones, left to right.
5. **Where is the answer?** In `cost[n]`, the last cell: the whole row is the prefix of length n.

Why may the cell be about a prefix here, when "the first `i` boxes" failed for the tower? Because nothing
carries over a cut: the vans behind a cut do not care how the parcels in front of it were loaded. Only their
total toll matters, and that is the number in the cell.

```python
INF = float("inf")                          # infinity can never win a min: "no way found yet"

def cheapest_toll(parcels, k):
    n = len(parcels)
    cost = [0] + [INF] * n                  # 1. and 3.: cost[0] = 0, the other cells unknown
    for i in range(1, n + 1):               # 4. prefixes from short to long
        heaviest = 0
        for size in range(1, min(k, i) + 1):        # 2. the last van takes `size` parcels
            j = i - size                            #    and begins at parcel j
            heaviest = max(heaviest, parcels[j])    #    the heaviest parcel in it
            cost[i] = min(cost[i], cost[j] + heaviest)
    return cost[n]                          # 5. the whole row
```

Mind the shift between the two lists: cell `i` is about `parcels[0]` to `parcels[i - 1]`. The table for
`[5, 9, 9, 2, 7]` and `k = 2`:

| `i` | last van takes 1 parcel | last van takes 2 parcels | `cost[i]` |
|---|---|---|---|
| 0 | | | 0 |
| 1 | `cost[0]` + 5 = 5 | | 5 |
| 2 | `cost[1]` + 9 = 14 | `cost[0]` + 9 = 9 | 9 |
| 3 | `cost[2]` + 9 = 18 | `cost[1]` + 9 = 14 | 14 |
| 4 | `cost[3]` + 2 = 16 | `cost[2]` + 9 = 18 | 16 |
| 5 | `cost[4]` + 7 = 23 | `cost[3]` + 7 = 21 | 21 |

::: trace table=cost hide=INF
The inner loop lets the last van grow to the left, one parcel at a time. Watch which cell of `cost` is read
for each size: the cell directly in front of the last van.

```python
parcels = [3, 8, 7, 2]
k = 2
INF = float("inf")
cost = [0] + [INF] * len(parcels)
for i in range(1, len(parcels) + 1):
    heaviest = 0
    for size in range(1, min(k, i) + 1):
        j = i - size
        heaviest = max(heaviest, parcels[j])
        if cost[j] + heaviest < cost[i]:
            cost[i] = cost[j] + heaviest  #? cost[i]
print(cost[-1])
```

The toll is 13: the vans are (3), (8, 7), (2). Cell 2 was written twice, first as 11 (a van for the 8 alone)
and then as 8 (the 3 and the 8 together), and that second value came from `cost[0]`, the empty prefix.
:::

**What it costs.** n cells, and each tries at most `k` sizes: **O(n × k) time** and **O(n) space**. When a
piece may have any length, a cell tries every place where the last piece could begin, which is every earlier
position: O(n²) again.

::: quiz
A van takes at most `k` parcels that stand next to each other, and its toll is its heaviest parcel.
`cost[i]` should be the smallest total toll for the first `i` parcels. This version creates the table without
a base case. What does `cheapest_toll([4, 8], 2)` return?

```python
INF = float("inf")

def cheapest_toll(parcels, k):
    n = len(parcels)
    cost = [INF] * (n + 1)
    for i in range(1, n + 1):
        heaviest = 0
        for size in range(1, min(k, i) + 1):
            j = i - size
            heaviest = max(heaviest, parcels[j])
            cost[i] = min(cost[i], cost[j] + heaviest)
    return cost[n]
```

- [ ] 8, both parcels in one van :: That is the right toll, but trace `cost[1]` first: its only candidate is `cost[0] + 4`. What does `cost[0]` hold in this version?
- [ ] 12, one van for each parcel :: That would be `cost[1] + 8` with `cost[1]` equal to 4. But `cost[1]` is worked out as `cost[0] + 4`, and `cost[0]` was never set to a number.
- [x] `inf` :: Yes. Every candidate is "what the parcels in front of the last van cost, plus the last van", and every such chain ends at `cost[0]`. If that cell is infinite, every cell stays infinite.
- [ ] It raises an `IndexError` :: The table has n + 1 cells and `j` is never below 0, so every index exists. The code runs and returns a useless value, which is harder to notice than a crash.
---
`cost[0] = 0` is the answer for the empty prefix. It is needed for the case "the last van takes everything that
is there", and it is the one cell the loops never work out.
:::

::: predict
A van takes at most `k` parcels that stand next to each other in the row, and its toll is the weight of its
heaviest parcel. `cost[i]` is the smallest total toll for the first `i` parcels. Work out the list this program
prints.

```python
def toll_table(parcels, k):
    cost = [0] + [float("inf")] * len(parcels)
    for i in range(1, len(parcels) + 1):
        heaviest = 0
        for size in range(1, min(k, i) + 1):
            j = i - size
            heaviest = max(heaviest, parcels[j])
            cost[i] = min(cost[i], cost[j] + heaviest)
    return cost

print(toll_table([1, 9, 9, 1], 2))
```

`cost[1]` is 1. `cost[2]` is the smaller of 1 + 9 (the 9 alone) and 0 + 9 (both parcels in one van): 9.
`cost[3]` is the smaller of 9 + 9 and `cost[1]` + 9 = 10, the two 9s sharing a van. `cost[4]` is the smaller of
10 + 1 and `cost[2]` + 9 = 18: 11. Loading two and two would pay 9 + 9 = 18. The best loading, (1), (9, 9),
(1), leaves two vans half empty.
:::

## Your turn

::: arrange
Build a function for a word game. Words are chosen from the list without changing their order, and every
chosen word must begin with the letter that the chosen word before it ends with. The function returns the
largest number of letters that the words of such a chain can have together.

```python
def most_letters_in_a_chain(words):
    best = [len(word) for word in words]
    for i in range(len(words)):
        for j in range(i):
            if words[j][-1] == words[i][0]:
                best[i] = max(best[i], best[j] + len(words[i]))
    return max(best)

print(most_letters_in_a_chain(["go", "on", "no", "elephant", "tiger"]))
```
:::

::: exercise ldp05 complete
Shape one with a different rule for "may follow", and with the chain itself as the answer. The table and the
loops are written. Fill in the look back, the place of the answer and the walk along `prev`.
:::

::: exercise ldp06 write
Shape two on your own. Decide what a cell means and what the last piece of a prefix is before you write the
loops.
:::

::: explain
Boxes arrive one after another, and a box may be put only on an earlier box that is heavier. Why does the table
for the tallest tower use the cell "the tallest tower with box `i` on top", and not "the tallest tower that can
be built from the first `i` boxes"? What does the choice cost?
---
Whether a new box may be added depends on the box it would stand on, so a cell must say which box is on top.
"The tallest tower from the first `i` boxes" is one number that hides its top box, and the tower that a later
box extends need not be the tallest one so far: a lower tower with a heavier top may take the box. With "box
`i` on top" every later box can check every earlier cell. The price is that a cell looks back at all earlier
cells, O(n²) in total, and that the answer is the largest cell, not the last one.
:::

## How to recognise it

- **Shape one: a best chain.** Items come in a fixed order, some may be left out, and a rule says whether a
  chosen item may follow the chosen item before it: heavier, later, matching ends. The question is the longest
  or the most valuable such selection. The cell is "the best chain that ends exactly here", it looks back at
  every earlier cell, and the answer is the best cell.
- **Shape two: a best cut.** A sequence is to be cut into consecutive pieces, and every piece is judged on its
  own: it has a cost, or it is allowed or not. The question is the cheapest cut, the fewest pieces, the number
  of ways, or whether there is a way at all. The cell is about a prefix, it tries every place where the last
  piece could begin, and the cell for the empty prefix is the base case.

Both cost O(n²), which is fine for a few thousand items. They are the wrong tool when a cell needs only the
cell before it, as in "the longest run of days on which the price rose": a run has no gaps, so one earlier cell
is enough, and that is a table of the lesson "From recursion to a table". And do not cut with a table when the
pieces have no cost of their own: the fewest vans for a row of parcels, with only a limit on the load of a van,
is found by filling each van as far as it goes.

Next, in the gym: alg70 (Longest Increasing Subsequence) asks for a best chain, and alg72 (Word Break) asks
whether a string can be cut into allowed pieces. For each, say what a cell means before you write a loop.
