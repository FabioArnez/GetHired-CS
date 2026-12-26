+++
id = "dp2"
title = "A table over amounts: take it or leave it"
minutes = 45
tier = "core"
requires = ["dp1"]
leads_to = ["alg69", "alg75"]
summary = "Fill a table with one column for every amount of a capacity or budget, in which each item is taken or left, and choose the direction of the loop."
+++

**After this lesson you can** recognise a problem in which something is used up, a capacity, a budget or a
length, fill a table with one column for every amount of it, in which every item is taken or left, and say in
which direction the amounts must be walked.

## Start with a guess

Try this question before any explanation. A wrong guess is fine: finding out that the simple rules fail is the
reason for the rest of the lesson.

::: quiz
A rucksack carries at most 6 kg. Four items lie on the table, and each can be packed once or left behind.
What is the largest total value that fits?

```text
item          A   B   C   D
weight (kg)   1   4   5   2
value         3   7   9   8
```

- [ ] 11: D and A, the two items that are worth the most per kilogram :: A sensible rule, and here it fails. D and A weigh 3 kg together, and no other item fits into the 3 kg that are left. Look for items that use all 6 kg.
- [ ] 12: C, the most valuable item, and A beside it :: "The most valuable first" fills 5 kg with C and leaves room for A alone. Two cheaper items can be worth more together than C and A.
- [x] 15: B and D :: Yes: 4 kg and 2 kg fill the rucksack exactly, for 7 + 8. Neither "best value per kilogram first" (11) nor "most valuable first" (12) finds it.
- [ ] 18: A, B and D :: Add up the weights: 1 + 4 + 2 is 7 kg, one more than the rucksack carries.
:::

No rule that looks at one item at a time finds the 15. What works is to consider every choice of items, and
the table of this lesson does that without doing any part of the work twice.

## The thing that is used up gets an index

In the last lesson a cell stood for a position: stone `i`, a path of length `i`. Here that is not enough. When
some items have been decided, what matters for the others is not only which items are left but also **how
much room** is left, and that can be any number from 0 to the capacity. So the table gets a second index, the
**amount** of room. This is the mark of the whole family: something is used up, and the table has one column
for every amount of it, from 0 to all of it.

The lesson on recursion that branches packed a rucksack with a recursion: decide item by item, skip or take,
with one call for every pair of an item and the room that is left. It also noted that the same pairs come
back many times. The table has one cell for each pair. The five questions:

1. **What does a cell mean?** `dp[i][c]` is the best total value that fits into a rucksack of capacity `c`
   when only the first `i` items may be used.
2. **Which earlier cells does it need?** Look at the last decision, the one about item `i`, which weighs `w`
   and is worth `v`. **Leave it:** the best that the first `i - 1` items do with the same capacity,
   `dp[i - 1][c]`. **Take it**, which is possible only if `w <= c`: its value, plus the best that the first
   `i - 1` items do with the room that remains, `dp[i - 1][c - w] + v`. The cell is the larger of the two.
3. **Where does it start?** In row 0: with no items the best value is 0, whatever the capacity.
4. **In which order is it filled?** Row by row from the top, because a cell reads two cells of the row above.
5. **Where is the answer?** In the bottom-right corner, `dp[n][cap]`: all the items, the full capacity.

```python
def best_value(weights, values, cap):
    n = len(weights)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]     # 1. dp[i][c]; 3. row 0 is all zeros
    for i in range(1, n + 1):                        # 4. the order: row by row
        w, v = weights[i - 1], values[i - 1]         # item i is at position i - 1 of the lists
        for c in range(cap + 1):
            if w > c:
                dp[i][c] = dp[i - 1][c]              # 2. it does not fit: leave it
            else:
                dp[i][c] = max(dp[i - 1][c], dp[i - 1][c - w] + v)     # 2. leave it, or take it
    return dp[n][cap]                                # 5. the answer: bottom right
```

The first line builds n + 1 separate rows of zeros. Here is the finished table for the four items of the
opening question:

```text
capacity         0   1   2   3   4   5   6
no item          0   0   0   0   0   0   0
A   1 kg, 3      0   3   3   3   3   3   3
B   4 kg, 7      0   3   3   3   7  10  10
C   5 kg, 9      0   3   3   3   7  10  12
D   2 kg, 8      0   3   8  11  11  11  15
```

Read two cells of row C. At capacity 5 item C fits, and yet the cell keeps the 10 from above (A and B): taking
C would use the whole capacity, 0 + 9. At capacity 6 taking wins: C, and in the 1 kg that remains the best of
the earlier rows, 3 + 9 = 12. So a cell does not ask "does the item fit?" but "is the rucksack better with it
or without it?".

Now step through the two rows in which that is decided. Rows 0 to 2 are written into the table already, so
that every step goes to the rows of C and D.

::: trace table=dp labels=dp[names] hide=names
Before a cell is written, look at the ringed cells in the row above: the one straight above is "leave it",
the one `w` columns to its left is "take it".

```python
names = "ABCD"
cap = 6
dp = [[0, 0, 0, 0, 0, 0, 0],
      [0, 3, 3, 3, 3, 3, 3],
      [0, 3, 3, 3, 7, 10, 10],
      [0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0]]
for i, w, v in [(3, 5, 9), (4, 2, 8)]:  # row, weight, value
    for c in range(cap + 1):
        if w > c:
            dp[i][c] = dp[i - 1][c]
        else:
            dp[i][c] = max(dp[i - 1][c], dp[i - 1][c - w] + v)  #? dp[i][c]
print(dp[4][cap])
```

Every cell read the row above and nothing else. The 15 in the corner came from the cell two columns to the
left in the row above, 7 + 8: item D on top of the best that A, B and C do with 4 kg.
:::

::: predict
A row of a rucksack table is worked out from the row above it. `above` holds the best values for the
capacities 0 to 6 with the items handled so far, and the item of the new row weighs 3 kg and is worth 5. What
does this program print?

```python
above = [0, 0, 6, 6, 6, 6, 6]
w, v = 3, 5
row = []
for c in range(7):
    if w > c:
        row.append(above[c])
    else:
        row.append(max(above[c], above[c - w] + v))
print(row)
```

At capacities 3 and 4 the new item fits and still loses: taking it leaves room for nothing that has a value,
`above[0] + 5` and `above[1] + 5`, and the 6 from above is better. From capacity 5 on, both fit together:
`above[2] + 5` is 11. If you wrote 11 at capacity 3 or 4, you added the item to the cell straight above. The
"take it" case reads the row above `w` columns to the left, where the room for the item has been set aside.
:::

## Reading the choices back

The table holds more than the best value. Read backwards from the answer, it also tells you which items the
answer is made of. The next block shows no code: you make the moves.

::: hand show=weights,values,dp,taken table=dp labels=dp[names] shade=dp[path]
This is the finished rucksack table for four items A to D, each of which can be packed once, and a capacity
of 6 kg. The lists give the weight and the value of each item, A first. The cell in the row of an item and the
column of a capacity holds the best value that fits into that capacity using only this item and the items
above it; row 0 stands for no items. Find out which items make up the answer by clicking the cells it came
from. First click the cell that holds the answer for all four items and 6 kg. Then, from the cell you are on,
look at the cell straight above it. If that cell holds the same value, the item of your row was left out:
click the cell above. If not, the item was taken: click the cell in the row above that lies as many columns to
the left as the item weighs. Go on until you have clicked a cell of row 0, then press Done. `taken` collects
the items that were taken.

```python
names = "ABCD"
weights = [1, 4, 5, 2]
values = [3, 7, 9, 8]
dp = [[0, 0, 0, 0, 0, 0, 0],
      [0, 3, 3, 3, 3, 3, 3],
      [0, 3, 3, 3, 7, 10, 10],
      [0, 3, 3, 3, 7, 10, 12],
      [0, 3, 8, 11, 11, 11, 15]]
taken = []
path = []
i, c = 4, 6
path.append((i, c))  #! pick dp[i][c]
while i > 0:
    took = dp[i][c] != dp[i - 1][c]
    up = c - weights[i - 1] if took else c
    path.append((i - 1, up))  #! pick dp[i - 1][up]
    if took:
        taken.append(names[i - 1])
    i, c = i - 1, up
```

D was taken (15 is not the 12 above it), C was left (7 stands above 7), B was taken and A was left: the answer
is made of D and B. Each step read one decision off the table, the same "leave it or take it" that filled the
cell, in the other direction.
:::

## One row is enough, walked from the large capacities down

Every row reads only the row above it. So one list will do: before an item is handled it holds the row above,
and afterwards the new row. The line for one cell becomes

```text
dp[c] = max(dp[c], dp[c - w] + v)
            leave    take
```

For this line to mean what it meant in the big table, both cells on its right-hand side must still hold the
values **from before this item**. `dp[c]` does: it is overwritten only now. `dp[c - w]` lies to the left of
`c`. If the loop walks the capacities upwards, it has been there already: that cell holds its value of the
new row, in which this item may be packed, and "taking" the item again packs it a second time. So walk
**downwards**, from `cap` to `w`: everything to the left of `c` is then still untouched. The capacities below
`w` need no visit. The item does not fit there, and "leave it" means the cell keeps its value.

Here is the last row of the table above, item D (2 kg, worth 8), added to the row before it in both
directions:

```text
capacity              0   1   2   3   4   5   6
before D              0   3   3   3   7  10  12
D, walking down       0   3   8  11  11  11  15     right
D, walking up         0   3   8  11  16  19  24     wrong: 16 is D twice, 24 is D three times
```

::: trace table=dp
The capacity is 6, and the list starts as the row after a first item (3 kg, worth 4). The loop adds two
more items, walking down. Check at every step that the ringed cell on the left still holds its old value.

```python
dp = [0, 0, 0, 4, 4, 4, 4]
for w, v in [(2, 3), (4, 6)]:  # weight, value
    for c in range(6, w - 1, -1):
        dp[c] = max(dp[c], dp[c - w] + v)  #? dp[c]
print(dp[6])
```

At capacity 4 the item of 2 kg read `dp[2]`, which was still 0, so the cell kept its 4. Walking up, `dp[2]`
would have been 3 by then, and the cell would have become 6: the same item twice.
:::

::: predict
A one-row rucksack table holds the best values for the capacities 0 to 6 with the items handled so far. This
program adds one more item, which weighs 2 kg and is worth 3, and walks the capacities upwards. What does it
print?

```python
dp = [0, 0, 0, 5, 5, 5, 5]
w, v = 2, 3
for c in range(w, 7):
    dp[c] = max(dp[c], dp[c - w] + v)
print(dp)
```

The 6 at capacity 4 is the new item twice, 3 + 3, and the 9 at capacity 6 is the new item three times: each
cell built on a cell to its left that already contained the item. Walking downwards gives
`[0, 0, 3, 5, 5, 8, 8]`, where 8 is the earlier item and the new one, each once.
:::

## When an item may be used again, walk upwards

Sometimes packing an item again is what the problem wants. *A rod of length `n` is cut into pieces of whole
lengths, and `price[k]` is what a piece of length `k` sells for. What is the most money the rod can bring?*
A piece length plays the part of an item: it uses up `k` of the length, it brings `price[k]`, and it may be
used as often as you like, since three pieces of length 2 are fine. The amount that is used up is the length
of rod.

So keep the one row, let `best[c]` be the most money for a rod of length `c`, and walk the lengths
**upwards**. Now `best[c - k]` is read after it has been updated for the same piece length. It may already
contain pieces of length `k`, and that is the freedom the problem gives.

```python run
def best_revenue(price, n):
    best = [0] * (n + 1)                    # 1. best[c]: most money for a rod of length c; 3. zeros
    for k in range(1, len(price)):          # every piece length, with its price
        for c in range(k, n + 1):           # 4. upwards: a piece length may be used again
            best[c] = max(best[c], best[c - k] + price[k])     # 2. none of length k, or one more
    return best[n]                          # 5. the answer

price = [0, 2, 5, 9, 10]                    # price[k] for a piece of length k; price[0] is not used
print([best_revenue(price, n) for n in range(8)])
```

Run it. The list holds the most money for the lengths 0 to 7: a rod of length 6 brings 18, as two pieces of
length 3. Then make the inner loop walk downwards, with `range(n, k - 1, -1)`, and run again: every piece
length is now used at most once, and the rod of length 6 brings only 16, as 1 + 2 + 3.

**The direction is the whole difference.** Downwards: each item at most once. Upwards: each item as often as
it fits.

## Four questions, one pair of loops

An outer loop over the items and an inner loop over the amounts, downwards or upwards: that pair of loops
answers four different questions. Only the line that combines "leave" and "take" changes, and with it the
values that the row starts with.

| the question | "leave" and "take" are combined with | cell 0 starts as | every other cell starts as |
|---|---|---|---|
| the best value that fits | `max(leave, take + v)` | 0 | 0 |
| the fewest items that make the amount exactly | `min(leave, take + 1)` | 0 | infinity |
| the number of ways to make the amount exactly | `leave + take` | 1 | 0 |
| can the amount be made exactly at all? | `leave or take` | `True` | `False` |

Here `leave` stands for the cell itself, `dp[c]`, and `take` for the cell that the item leads back to,
`dp[c - w]`. In the last three rows the amount has to be hit **exactly**, so a cell must be able to say "this
amount cannot be made". Amount 0 can always be made, by taking nothing: 0 items, 1 way, `True`. Every other
cell starts as "cannot be made" and keeps that value until some item reaches it. Under a `min` that value is
`float("inf")`, Python's infinity: it loses against every real count, and infinity plus 1 is still infinity,
so it passes on to the cells that build on it. A last cell that is still infinite at the end means that there
is no answer.

Counting has one more trap. With the items in the outer loop, a selection is built item by item: first all
the pieces of one kind, then all of the next. So 2 + 3 and 3 + 2 are one selection, counted once. The last
lesson counted garden paths with the length in the outer loop and the plank sizes inside it, and there 1 + 3
and 3 + 1 were two paths. Which loop is outside decides whether the order counts.

::: quiz
A one-row table is to hold, for every amount from 0 to `n`, the fewest pieces that add up to exactly that
amount. Its cells are combined with `min`. With which values must the list start?

- [ ] Every cell is 0 :: 0 means "no piece is needed", and that is true for amount 0 only. Under a `min` nothing beats a 0, so every cell would stay 0.
- [ ] Cell 0 is 0 and every other cell is -1 :: -1 is a common way to *report* "it cannot be done" at the very end. Inside the table it is smaller than every real count, so `min` would keep it everywhere.
- [x] Cell 0 is 0 and every other cell is `float("inf")` :: Amount 0 needs no piece. Every other amount "cannot be made" so far, and infinity is the value that loses every `min` and stays infinite when 1 is added.
- [ ] Cell 0 is 1 and every other cell is 0 :: Those are the starting values for counting ways: one way to make nothing, no way yet for the rest. A table of fewest pieces holds counts of pieces.
:::

## What it costs

The big table has (n + 1) × (cap + 1) cells for n items, and each takes a fixed amount of work: **O(n · cap)
time and space**. One row brings the space down to **O(cap)**, at a price: the rows above are gone, so the
choices can no longer be read back.

Look at what that product contains: the capacity itself, a number that stands in the input, and not the
length of the input. 30 items and a capacity of 1 000 make 30 000 cells. The same 30 items and a capacity of
5 000 000 000 make 150 000 000 000 cells, although the input is no longer than before. A table over amounts is
fast only while the amount is a small number, so read the limit on the amount before you choose it.

In an interview you would say: "O(n · cap) time, and O(cap) space with one row. That is fine for a capacity in
the thousands, and no use for one in the billions."

::: quiz
The one-row table for the rucksack takes about n × cap steps for n items and a capacity of `cap`. Which of
these inputs is far too large for it?

- [ ] 2 000 items and a capacity of 500 :: Many items, but multiply: 2 000 × 500 is a million cell updates, which is quick.
- [x] 20 items and a capacity of 3 000 000 000 :: Yes. A list of three billion cells, walked once for every item: 60 billion updates. The number of items is tiny, but the table is as wide as the capacity is large.
- [ ] 400 items and a capacity of 40 000 :: That is 16 million cell updates. Not instant in Python, but it finishes, and the list has only 40 001 cells.
- [ ] None of them: 20, 400 or 2 000 items are all small inputs :: The number of items is one factor of the cost. The other is the capacity, and one of the three capacities is enormous.
:::

::: note Names you will hear
The rucksack problem is known as the **knapsack problem**: **0/1 knapsack** when each item may be used once,
**unbounded knapsack** when it may be used as often as you like. A cost such as O(n · cap), which depends on
the size of a number in the input and not only on how many numbers there are, is called
**pseudo-polynomial**.
:::

## Your turn

::: arrange
Build the rucksack with one row: for every item the capacities are walked from the full one down to the
weight of the item. The program prints the best value for the four items of this lesson.

```python
def best_value(weights, values, cap):
    dp = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for c in range(cap, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap]

print(best_value([1, 4, 5, 2], [3, 7, 9, 8], 6))
```
:::

::: exercise ldp03 complete
The rucksack of the lesson on recursion that branches, which counted the ways to pack it with a tree of
calls. Now the count comes from one row. Fill in what the row starts with, and the loop over the capacities
with its combining line.
:::

::: exercise ldp04 write
A count with unlimited use, on your own. Decide which loop is outside, in which direction the amounts are
walked, and what the row starts with.
:::

::: explain
A one-row rucksack table is updated with `dp[c] = max(dp[c], dp[c - w] + v)` for every item of weight `w` and
value `v`. Why must `c` run from the capacity down to `w` when each item may be packed only once, and for
which kind of problem is it right to let `c` run upwards?
---
The line needs `dp[c - w]` as it was before this item was handled: the best value without the item. That cell
lies to the left of `c`. Walking down, the cells to the left have not been touched yet, so they still hold the
old row. Walking up, `dp[c - w]` has already been updated and may contain the item, so adding `v` packs the
item a second time. That is wrong for "each item once" and right when an item may be used as often as it
fits, as with the pieces of a rod.
:::

## How to recognise it

- **Something is used up**: a capacity, a budget, a total, a length. Every item costs some of it, in whole
  numbers.
- **Every item is taken or left**, once or as often as you like, and the order in which the items are taken
  does not matter.
- **The question is about the best, the fewest, how many ways, or whether it can be done at all.**
- **The amount is small**, in the thousands. That limit in a problem statement is the author telling you that
  a table over amounts is meant.

It does not apply when the amount is huge or is not a whole number: there are no columns to index. And when
items may be cut, so that half an item brings half its value, no table is needed: taking the best value per
kilogram first is then right.

Say the plan aloud before you code: "one row over the amounts, the items outside, downwards because each item
is used once", or "upwards because it may be used again", and what the row starts with.

Next, in the gym: alg69 (Coin Change) asks for the fewest pieces. alg75 (Partition Equal Subset Sum) is a
yes-or-no question in which you first have to find the amount yourself. For both, settle the direction and
the starting values before you write the loops.
