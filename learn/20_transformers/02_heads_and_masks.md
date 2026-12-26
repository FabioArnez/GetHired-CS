+++
id = "att2"
title = "Heads and masks"
minutes = 50
tier = "core"
requires = ["att1", "mod3"]
leads_to = ["ar02", "ar03"]
summary = "Cut vectors into heads and put them back without scrambling, and decide with a mask who may look at whom."
+++

**After this lesson you can** say why attention runs several small lookups side by side, cut the vectors into heads and
join them again without mixing up numbers, write down who may look at whom as a table of True and False, and apply that
table at the right moment.

## Start with a guess

In attention every position asks a question (its **query**), compares it with the **key** of every position, turns the
scores into shares that add up to 1, and receives the mixture of the **values** with these shares. Guess first; a wrong
answer is fine.

::: predict
A lookup with three keys gives two of them equal shares. `a` and `b` are the values of the three keys in two different
situations. What are the two lines?

```python
import torch

shares = torch.tensor([0.5, 0.5, 0.0])
a = torch.tensor([2.0, 10.0, 1.0])
b = torch.tensor([5.0, 7.0, 1.0])
print((shares @ a).item())
print((shares @ b).item())
```

Both print 6.0. A lookup returns one mixture, and a mixture does not say what went into it. Whoever needs both values, and
not their middle, needs two lookups.
:::

## Several small lookups in place of one

A word in a sentence may need its verb, the noun it refers to and the word before it. One lookup has one set of shares and
returns one blend of the three. So a transformer layer runs several lookups at once, each with queries, keys and values of
its own. Each of them is called a **head**.

To keep the cost the same, the heads divide the vector among themselves. With dim = 12 and 3 heads, each head works with
queries, keys and values of length 4. Afterwards the 3 results of length 4 are put side by side, which gives 12 numbers
again, and a last matrix (dim, dim) mixes what the heads have found.

| | with 1 head | with H heads of width dim / H |
|---|---|---|
| parameters (four matrices of dim * dim) | 4 * dim² | the same |
| multiplications for the scores, T positions | T * T * dim | H * T * T * (dim / H): the same |
| cells in the tables of shares | T * T | H * T * T |
| the scores are divided by | sqrt(dim) | sqrt(dim / H), the length that a head really uses |

The width dim / H is a convention, and a convenient one: H becomes a free choice that costs no parameters. The price is
that each head compares shorter vectors.

::: quiz
A layer with vectors of length 512 is changed from 8 heads to 16. Each head gets 512 / H numbers, as usual. What
changes?

- [ ] It has twice as many parameters, because every head has matrices of its own :: Each head does have its own. But how wide are they, when 16 heads divide 512 numbers among themselves?
- [ ] The scores take about twice as many multiplications :: Twice as many tables, that is true. Each cell is a dot product: of which length?
- [ ] Nothing, because the heads are averaged at the end :: They are put side by side, not averaged. What does each head keep for itself on the way?
- [x] It has twice as many shares, and the same parameters :: 16 tables in place of 8. Each score is a sum over 32 numbers and no longer over 64, so the multiplications stay the same too.
:::

## Cutting and joining without scrambling

The heads should not run in a Python loop. The matrix product treats the last two axes as a matrix and all axes in front
as a stack, so the head axis must stand **in front of** the time axis: (heads, time, head_dim). The numbers arrive as
(time, dim). The three steps from the lesson "From arrays to tensors" lead there:

```text
(time, dim)
   split    the last axis into (heads, head_dim)    (time, heads, head_dim)
   move     the head axis to the front              (heads, time, head_dim)
   ... every head does its lookup ...               (heads, time, head_dim)
   move     the head axis back                      (time, heads, head_dim)
   merge    heads and head_dim                      (time, dim)
```

**What is safe.** Splitting the last axis is always safe: feature number f belongs to head `f // head_dim`, the slow part
comes first. Moving axes is safe. Merging is safe when heads and head_dim are neighbours, in this order.

**What scrambles.** A reshape straight from (time, dim) to (heads, time, head_dim), or straight back. The number of
elements fits, so there is no error. But a reshape keeps the reading order, and it fills head 0 with the first
**positions** and not with the first **features**.

The trace does the cutting with slices, one per head, so that you can see what has to come out. Every number says where it
belongs: 23 is position 2, feature 3.

::: trace hide=first,second,back
4 positions, 6 features, 2 heads with 3 features each. `heads` is right, `wrong` has the same shape.

```python
import torch

x = torch.tensor([[0, 1, 2, 3, 4, 5],
                  [10, 11, 12, 13, 14, 15],
                  [20, 21, 22, 23, 24, 25],
                  [30, 31, 32, 33, 34, 35]])
first = x[:, 0:3]
second = x[:, 3:6]
heads = torch.stack([first, second])  #? heads.shape
one = heads[1, 0]  #? one
wrong = x.reshape(2, 4, 3)
bad = wrong[1, 0]  #? bad
back = torch.cat([heads[0], heads[1]], dim=1)
same = torch.equal(back, x)
```

`heads[1, 0]` holds features 3 to 5 of position 0. `wrong[1, 0]` holds features 0 to 2 of position 2: head 1 has received
other positions and not other features. Nothing raises an error, so test this step with numbers that say where they come
from.
:::

With a batch, one more axis stands in front, and nothing else changes: (batch, heads, time, head_dim). In cross-attention,
where the queries come from one sequence and keys and values from another, the two time axes have different lengths.

## Who may look at whom

So far every position looks at every position. Often it must not:

- **Looking back only** (a **causal** mask). A language model learns to predict the next word at every position at the same
  time. If position 2 could look at position 3, it would read the answer.
- **Padding.** Short sequences in a batch are filled up. The filler has keys and values like everything else, and nobody
  should collect anything from it.

Such a rule is a table of True and False with the same axes as the scores. **The row is the position that looks, the
column is the position that is looked at.** Here True means "may look". For 4 positions, of which the last is filler:

```text
                    looking back only        padding               both rules
looked at ->        0 1 2 3                  0 1 2 3               0 1 2 3
row 0 looks         T . . .                  T T T .               T . . .
row 1 looks         T T . .                  T T T .               T T . .
row 2 looks         T T T .                  T T T .               T T T .
row 3 looks         T T T T                  T T T .               T T T .
```

A padded position is a matter of **columns**: nobody may look at it. Its own row may stay as it is. That row produces a
useless result, but the column is closed, so no other position reads it. (The loss has to leave it out as well.)

When a model generates text for a whole batch, the padding usually stands on the left. Then something new happens.

::: hand show=words,may_look labels=may_look[words,words]
Four positions, and position 0 is filler (`-`). A position may look at another one if **both** rules allow it: it may
look only at itself and at positions before it, and nobody may look at filler. In `may_look` the row is the position that
looks, the column the position that is looked at. All cells are False (F) at the start. Click every cell that has to
become True, in reading order: upper rows first, and from left to right within a row. You are finished when no such cell
is left.

```python
import torch

words = ["-", "she", "is", "in"]
real = [False, True, True, True]
may_look = torch.zeros(4, 4, dtype=torch.bool)
for i in range(4):
    for j in range(4):
        if j <= i and real[j]:
            may_look[i, j] = True  #! pick may_look[i, j]
```

Column 0 is empty, because nobody looks at filler. That leaves nothing at all for row 0: the filler may not even look at
itself. Such a row needs special care, as the next section shows.
:::

## Close the door before the shares are computed

Take the scores 2, 1, 3, and the third key is forbidden. There are three ideas for keeping it out, and only one works:

| | what the softmax sees | shares | result |
|---|---|---|---|
| set the **share** to 0 afterwards | 2, 1, 3 | 0.24, 0.09, 0 | the shares add up to 0.33 |
| set the **score** to 0 | 2, 1, 0 | 0.67, 0.24, 0.09 | the forbidden key still gets 0.09 |
| set the score to **minus infinity** | 2, 1, -inf | 0.73, 0.27, 0 | right |

Every share is divided by a sum over all keys. In the first row the forbidden key is still part of that sum, so the others
get too little. A score of 0 is an ordinary score, and `exp(0)` is 1. Only `exp(-inf)` is exactly 0: the key drops out of
the numerator and of the sum, as if it had never been there.

::: predict
All values are 8, so every proper mixture is 8 too. The third key is forbidden. What are the two lines, rounded to one
place?

```python
import torch

scores = torch.tensor([1.0, 1.0, 1.0, 1.0])
allowed = torch.tensor([True, True, False, True])
values = torch.tensor([8.0, 8.0, 8.0, 8.0])
late = scores.softmax(dim=0) * allowed
early = scores.masked_fill(~allowed, float("-inf")).softmax(dim=0)
print(round((late @ values).item(), 1))
print(round((early @ values).item(), 1))
```

`late` is 0.25, 0.25, 0, 0.25. These shares add up to 0.75, so the mixture is 6.0. `early` divides by a sum over the three
allowed keys: three shares of one third, and the mixture is 8.0.
:::

::: trace
`allowed` is the row of the mask for one query. Watch what the last softmax makes of a row without any allowed key.

```python
import torch

scores = torch.tensor([2., 30., 2., 9., 2.])
allowed = torch.tensor([True, False, True, False, False])
values = torch.tensor([10., 40., 20., 80., 70.])
cut = scores.masked_fill(~allowed, float("-inf"))  #? cut[1]
shares = cut.softmax(dim=0)  #? shares
mix = shares @ values  #? mix.item()
nobody = torch.zeros(5, dtype=torch.bool)
empty = scores.masked_fill(~nobody, float("-inf"))
broken = empty.softmax(dim=0)
next_layer = 0.0 * broken[0]
```

`masked_fill` fills where its mask is True, so a mask that says "allowed" is turned round with `~`. In the empty row every
share is 0 / 0, which is nan ("not a number").
:::

The last line of the trace shows why an **empty row** is dangerous even if it belongs to a filler: zero times nan is nan.
In the next layer the other positions give this filler a share of 0, and still its nan enters their sums. There are two
usual repairs: let every position look at itself in any case, or replace the shares of an empty row by 0 after the
softmax, so that its result is a vector of zeros.

## Combining rules

A cell must be allowed by every rule, so masks in the sense "may look" are combined with `&`, cell by cell. Their shapes
usually differ, because each rule depends on other axes. The table of scores has the axes (batch, heads, queries, keys).
For each rule, ask of every axis: **does the rule depend on it?** If so, the mask has the full length there. If not, it has
the length 1 and is stretched.

- Looking back depends on the query and the key: (1, 1, queries, keys). Axes of length 1 at the left may be left out.
- Padding depends on the sequence and the key: (batch, 1, 1, keys). Those in the middle have to be written.

::: predict
Two sequences of 3 positions; the first one ends with a filler. `back` is the rule "look back only", True means "may
look". What are the two lines?

```python
import torch

back = torch.tensor([[True, False, False], [True, True, False], [True, True, True]])
real = torch.tensor([[True, True, False], [True, True, True]])   # (sequences, positions)
both = back & real[:, None, :]
print(tuple(both.shape))
print(both.sum(dim=2).tolist())
```

`real[:, None, :]` has shape (2, 1, 3): every row of a sequence gets the same columns. Against (3, 3) that gives (2, 3, 3).
The sum counts what each position may see. In the first sequence it is 1, 2, 2, because the last position loses the filler
(itself). In the second it is 1, 2, 3.
:::

::: quiz
A batch holds 6 sequences of 6 positions, one head. `scores` has shape (6, 6, 6) for (sequence, query, key), and `real`
has shape (6, 6) for (sequence, position), True for real words. Someone writes `scores.masked_fill(~real, -inf)`. It
runs. What does it do?

- [ ] What was intended: each sequence hides its own filler :: Write (6, 6) under (6, 6, 6) from the right. Which axis of `scores` does the sequence axis of `real` meet?
- [x] In every sequence, query i is given the padding of sequence i :: The first axis of `real` lands on the query axis. With 5 sequences there would be an error; with equal lengths nobody notices.
- [ ] It hides the rows of the filler and not the columns :: The last axis of `real` meets the last axis of `scores`, and those are the columns. The other axis is the problem.
- [ ] It hides everything, because `~real` is True for the real words :: `~real` is True for the filler, and `masked_fill` fills there. That part is right.
:::

::: note True means what?
There is no agreement. In this gym, and in PyTorch's function `F.scaled_dot_product_attention`, a True in a boolean mask
means "may look". In the layer `nn.MultiheadAttention`, True means "may **not** look". Swapping the two raises no error.
Say your convention aloud, and convert with `~`.
:::

## Your turn

::: arrange
Position 3 of a sequence may look back only. Print its shares of all five positions.

```python
import torch
scores = torch.tensor([1.0, 1.0, 1.0, 1.0, 9.0])
may_look = torch.tensor([True, True, True, True, False])
cut = scores.masked_fill(~may_look, float("-inf"))
shares = cut.softmax(dim=0)
print(shares.tolist())
```
:::

::: exercise latt03 complete
Which head matters? Switch some of them off and see what changes. The heads have to be found inside the joined vectors
first.
:::

::: exercise latt04 write
Some heads obey a rule, others may look anywhere, filler is closed to all, and everybody may look at itself. Write down
which axes each rule depends on before you combine them.
:::

::: explain
A colleague computes the shares first, sets the forbidden ones to 0, and divides every row by its new sum. On paper this
gives the right shares. What can still go wrong, and what is the better way?
---
If a forbidden key has by far the highest score, it takes nearly the whole sum, and the allowed shares may be so small that
they are stored as 0. The new sum is then 0 as well, and 0 / 0 is nan, although allowed keys exist. Setting the forbidden
scores to minus infinity before the softmax takes them out of the sum from the start, so the allowed scores are compared
only with each other.
:::

## How to recognise it

Think of a mask whenever somebody asks "may this position know that?": the future in a prediction, filler in a batch. The
symptom of a missing one is a training loss that is suspiciously low, with a model that fails when it has to generate, or
a result that changes with the padding. The test is quick: change an input that a position must not see, and check that
its result stays the same.

An interviewer will ask why there are several heads and what they cost, why the mask is applied before the softmax, and
which shape a padding mask needs. In the gym, "Multi-Head Attention" (ar02) asks for the whole module, with the shape of
every tensor said aloud, and "Attention Masks: Causal, Padding, Sliding Window, Block-Causal" (ar03) turns rules like the
ones above into tables without a loop.
