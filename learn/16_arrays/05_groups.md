+++
id = "arr5"
title = "Sums and means per group"
minutes = 45
tier = "core"
requires = ["arr1", "arr2", "arr4"]
leads_to = ["np03", "np09", "np20"]
summary = "Add up values per group with labels as positions, without losing any, and handle groups that are empty."
+++

**After this lesson you can** compute counts, sums, means and maxima per group without a Python loop, say why
`total[labels] += values` loses numbers, and decide what a group without members should give.

## Start with a guess

Three payments go to three accounts, numbered 0, 1 and 2. `labels` says which account each payment belongs to. Guess
the result; a wrong answer is fine, and most people get this one wrong the first time.

::: predict
What does this print?

```python
import numpy as np

labels = np.array([0, 2, 2])
values = np.array([5, 4, 4])
total = np.zeros(3, dtype=int)
total[labels] += values
print(total.tolist())
```

Account 2 received two payments of 4, so its total should be 8. The program gives it 4: one of the two additions is
lost, without an error or a warning. The next section shows where it went.
:::

## Where the lost additions go

The data has a common form: one array of **values** and one array of **labels** of the same length. The label is a whole
number from 0 to k - 1, and it is used as a **position** in a result with k cells, one for each group.

`total[labels] += values` looks like a loop that adds one value after another. It is three whole-array steps:

1. **Read**: `old = total[labels]` picks one number per value. A group that is named three times is read three times, and
   each copy holds the same old total.
2. **Add**: `new = old + values`. No copy knows of the others.
3. **Write**: `total[labels] = new`. A group that is named three times is written three times, and only one write
   survives. NumPy does not promise which one.

The trace does the three steps, and then the loop you had in mind. Watch the cells that are read and written.

::: trace table=total,right
Four payments, three of them to account 1. The accounts already hold some money.

```python
import numpy as np

labels = np.array([1, 1, 3, 1])
values = np.array([6, 6, 2, 6])
total = np.array([10, 20, 30, 40])
old = total[labels]  #? old
new = old + values
total[labels] = new  #? total
right = np.array([10, 20, 30, 40])
for i in range(4):
    right[labels[i]] += values[i]
lost = int(right.sum() - total.sum())  #? lost
```

In the loop, every round reads what the round before has written, so all four additions count. In the three steps, all
reading was over before the first write.
:::

So `x[labels] += ...` is safe only if no label occurs twice.

## Three ways that keep every addition

**Count and add with `np.bincount`.** It is made for labels:

- `np.bincount(labels)` counts how often 0, 1, 2, ... occur.
- `np.bincount(labels, weights=values)` adds up the values with each label. The result is always float.
- `minlength=k` makes the result at least k long. Without it, the length is the largest label that occurs, plus 1.

The labels must be one axis of whole numbers, none of them negative.

::: quiz
A company has 5 shops, numbered 0 to 4. Every evening a program computes `np.bincount(shop)`, the number of sales per
shop, and stacks the results of 30 evenings into a table. On some evenings the stacking fails because the lengths
differ. What happened on those evenings?

- [ ] One of the shops in the middle sold nothing :: Try it: `np.bincount(np.array([0, 2]))` gives `[1, 0, 1]`. A gap in the middle becomes a 0 and keeps its cell.
- [x] The last shop sold nothing :: The result ends at the largest label that occurs. With `minlength=5` a missing last shop gets its 0, and every evening gives 5 numbers.
- [ ] A shop sold more than once :: That makes a count larger than 1. Does it change how many counts there are?
- [ ] The sales were not sorted by shop :: `bincount` never needs sorted labels: it visits them one by one and adds to the cell each one names.
:::

**Add in place with `np.add.at(total, labels, values)`.** It does what the loop does, in compiled code: for every label in
turn, add the value to that cell. It writes into an array that exists already, so you can go on adding to old totals.
Start from `np.zeros(k)`, which holds floats: an integer `total` cannot hold fractions. Other operations have the same
`.at`, and one of them comes up below.

**Multiply by a table of memberships.** Write the labels as a grid with one row per value and one column per group: a 1 in
the column of its own group, 0 elsewhere. Such a row is called **one-hot**. Summing down the columns then gives
something per group. The trace fills the grid with a loop to show what it means.

::: trace
`rows` has shape (4, 3): four values, three groups. Work out each sum down a column before you go on.

```python
import numpy as np

labels = np.array([0, 2, 2, 0])
values = np.array([5, 4, 3, 1])
rows = np.zeros((4, 3), dtype=int)
for i in range(4):
    rows[i, labels[i]] = 1
counts = rows.sum(axis=0)  #? counts
totals = values @ rows  #? totals
```

`values @ rows` multiplies every row by its value and adds the rows up: shape (4,) with (4, 3) gives (3,). Group 1 has a
column of zeros, so it gets a 0 and keeps its place.
:::

This costs more: the grid has n * k cells, nearly all of them 0. For a million values and a thousand groups that is a
billion cells. It is worth it when k is small, or when the rows are **not** one-hot. A value may belong half to group 0
and half to group 2, with the row `[0.5, 0, 0.5]`. The same product then gives each group its share, which no list of
labels can express.

::: quiz
`rows` has shape (n, k). Row i holds a 1 in the column of the group of item i, and 0 elsewhere. What is
`rows.sum(axis=0)`?

- [x] The number of items in each group :: The rows disappear and k numbers stay. Every item adds a 1 to the column of its own group.
- [ ] n ones, because every row holds a single 1 :: That is the sum along each row, `axis=1`. Which axis disappears here?
- [ ] The label of every item :: A label is the place of the 1 within a row. A sum cannot tell places apart. And how many numbers does this result have?
- [ ] The sum of the values in each group :: The values do not occur in `rows`. They come in with a product, `values @ rows`.
:::

Compare the three on a larger example. The loop is the plain Python version.

```python run
import time
import numpy as np

rng = np.random.default_rng(0)
n, k = 200_000, 50
labels = rng.integers(0, k, size=n)
values = rng.random(n)

def loop():
    total = np.zeros(k)
    for g, v in zip(labels, values):
        total[g] += v
    return total

def add_at():
    total = np.zeros(k)
    np.add.at(total, labels, values)
    return total

def bincount():
    return np.bincount(labels, weights=values, minlength=k)

for f in (loop, add_at, bincount):
    start = time.perf_counter()
    result = f()
    ms = (time.perf_counter() - start) * 1000
    print(f"{f.__name__:9} {ms:7.2f} ms   total of group 0: {result[0]:.4f}")
```

Which of the last two is faster depends on the version of NumPy: `np.add.at` was slow for years. Choose `bincount` for
counts and sums of single numbers, and `np.add.at` when you add into an array that is there already.

## Means, and groups without members

A mean per group is a sum per group divided by a count per group, both of shape (k,). The trouble is a group without
members: its sum is 0, its count is 0, and 0 / 0 is `nan`, "not a number". NumPy warns and goes on, and a sum,
a mean or a maximum that includes the `nan` becomes `nan` too.

```python run
import numpy as np

labels = np.array([0, 2, 2])
waiting = np.array([6.0, 1.0, 4.0])          # minutes, for three customers at counters 0, 2 and 2
total = np.bincount(labels, weights=waiting, minlength=4)
count = np.bincount(labels, minlength=4)
print(total.tolist(), count.tolist())
mean = total / count                         # counters 1 and 3 had no customer
print(mean.tolist())
print(mean.max())                            # the longest mean waiting time?
```

No formula tells you what the mean of nothing is. **Decide, and say it aloud**: 0, the overall mean, the value from the
last round, or `nan` on purpose. Then write it so that the division by zero never happens:

- For 0: divide by `np.maximum(count, 1)`. A count of 0 becomes 1, and 0 / 1 is 0. All other counts are at least 1
  already and stay what they are.
- For any other value: do that division first, then choose with `np.where(count > 0, ..., other)`.

`np.where(count > 0, total / count, 0)` gives the right numbers and still warns. Both choices are computed for every
cell before `np.where` picks one, so the division by zero has happened.

::: quiz
`total` and `count` have one entry per group, and some groups are empty: total 0, count 0. Empty groups should get the
mean 0, all other means must be exact, and no warning may appear. Which line does it?

- [ ] `np.where(count > 0, total / count, 0)` :: The numbers are right. When is `total / count` computed: before or after the choice?
- [ ] `total / (count + 1)` :: Nothing is divided by zero. But work out the mean of a group with total 6 and count 2.
- [ ] `total[count > 0] / count[count > 0]` :: Exact and without a warning. How many entries does the result have, and which group does entry 1 belong to now?
- [x] `total / np.maximum(count, 1)` :: Only a count of 0 changes, to 1, and 0 / 1 is 0. The result keeps one entry per group.
:::

## Back to the members

Often every value needs the number of its own group: its share of the total, its distance from the mean. The labels do
that as well, this time for reading: with `per_group` of shape (k,) and `labels` of shape (n,), `per_group[labels]` has
the shape of the index, (n,). Reading the same cell many times is
harmless. It is writing to the same cell many times that loses numbers.

::: predict
Six children were put into teams. Work out the size of each team first.

```python
import numpy as np

team = np.array([1, 0, 1, 2, 1, 0])
size = np.bincount(team)
print(size[team].tolist())
```

`size` is `[2, 3, 1]`, one number per team. Indexed with `team`, it gives every child the size of its own team: six
numbers, in the order of the children.
:::

The two directions belong together: `bincount` goes from n values to k groups, `[labels]` goes from k groups back to n
values.

## Not only sums: the largest value per group

`bincount` can only add. For the largest value of every group, keep the best one seen so far for each group and compare
every new value with it. Do this by hand once.

::: hand show=labels,values,best
Go through `values` from left to right. The number at the same position in `labels` says to which group a value belongs.
`best` has one cell per group and holds the largest value of that group so far; it starts at 0 everywhere. Whenever a
value is larger than the cell of its group, click that cell **in `best`**, and the value is written there. If it is not
larger, go on to the next value without a click. You have finished after the last value.

```python
import numpy as np

labels = np.array([2, 0, 2, 0, 1, 2])
values = np.array([4, 6, 3, 8, 5, 7])
best = np.zeros(3, dtype=int)
for i in range(6):
    if values[i] > best[labels[i]]:
        best[labels[i]] = values[i]  #! pick best[labels[i]]
```

The 3 changed nothing, because group 2 already held a 4. The result `[8, 5, 7]` does not depend on the order of the
values, although the number of clicks does.
:::

NumPy does this with `np.maximum.at(best, labels, values)`. Start `best` at `-np.inf` if values can be negative. A group
without members then keeps `-np.inf`, which is again something to decide about.

::: note When the labels are words or large numbers
Labels have to be positions: small whole numbers from 0. For anything else, let NumPy number them:
`names, labels = np.unique(city, return_inverse=True)`. `names` holds the different cities in sorted order, and
`labels` holds, for every entry of `city`, its position in `names`. After that, `names[g]` says what group g is called.
:::

## What it costs

For n values and k groups:

- **`np.bincount`, `np.add.at`, `np.maximum.at`**: O(n + k) time, O(k) memory for the result.
- **One-hot rows and a product**: O(n * k) time and memory.
- **A loop over the groups with a mask**, `values[labels == g].sum()` for every g: O(n * k) time as well, since every mask
  looks at all n labels. It is easy to read and fine for a handful of groups.

## Your turn

::: arrange
Four people bought raffle tickets, two in each of two teams. Print what share of its team's tickets each person holds.

```python
import numpy as np
team = np.array([0, 1, 0, 1])
tickets = np.array([1, 2, 3, 6])
per_team = np.bincount(team, weights=tickets)
own_team = per_team[team]
share = tickets / own_team
print(share.tolist())
```
:::

::: exercise larr09 complete
A list of sales, and shops that may have sold nothing. Fill in the sums per shop, then a mean price that does not
stumble over the empty shops.
:::

::: exercise larr10 write
Measure every value from the mean of its own group. This time nobody tells you how many groups there are.
:::

::: explain
Why does `total[labels] += values` lose additions when a label occurs twice, and why does `np.add.at` not?
---
The first form reads all cells, adds, and then writes all cells. Two values with the same label start from the same old
total and write to the same cell, so one result overwrites the other. `np.add.at` handles one label after another:
each addition starts from what the last one has written, so nothing is lost.
:::

## How to recognize it

"Per", "by" and "for each" followed by a category: sales per shop, mean error by class, points for each cluster. The data
holds one label per value, and the result has one cell per category. Ask three questions: how many groups are there, can
one be empty, and does the result go back to the values?

If every group has the same number of values and they stand next to each other, you need none of this: a reshape and a
sum along an axis do it. In the gym you meet labels as positions in "One-Hot, Cross-Entropy and Its Gradient" (np03),
groups that can run empty in "k-Means with k-means++ Initialization" (np09), and values that belong to several groups at
once in "Gaussian Mixture Model with EM" (np20).
