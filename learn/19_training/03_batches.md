+++
id = "mod3"
title = "Batches of things of unequal length"
minutes = 50
tier = "core"
requires = ["ten1", "ten2", "mod2"]
leads_to = ["pt08"]
summary = "Turn single examples of different lengths into one block, and keep the filling out of every result."
+++

**After this lesson you can** say what a `Dataset`, a `DataLoader` and a `collate_fn` each contribute to a batch, put
sequences of different lengths into one tensor, and keep the filling out of means, maxima, last positions and losses.

## Start with a guess

Two sequences stand in one tensor. The first has only 2 numbers, so it was filled up with zeros. Guess first; a wrong
answer is fine.

::: predict
Row 0 holds the sequence 4, 6, filled up with zeros to length 4. Row 1 holds a sequence of length 4. What does this
print?

```python
import torch

x = torch.tensor([[4.0, 6.0, 0.0, 0.0],
                  [1.0, 2.0, 3.0, 2.0]])
print(x.mean(dim=1).tolist())
```

The mean of 4 and 6 is 5, but the program prints 2.5 for row 0: it divides 10 by 4, because a tensor does not know
which of its cells are filling. Nothing looks wrong, and the shorter the sequence, the larger the error.
:::

## Who does what: from one example to a batch

A training loop wants batches; a file or a simulator gives single examples. Three parts lie between them:

- A **`Dataset`** answers two questions: how many examples are there (`__len__`), and what is example number i
  (`__getitem__`). It need not hold the examples. It may read or compute one when asked.
- A **`DataLoader`** draws an order (a new one in every pass with `shuffle=True`), cuts it into batches of example
  numbers and fetches those examples.
- The **`collate_fn`** is the function to which the loader hands the list of fetched examples. What it returns is what
  the training loop receives. ("Collate" means "put sheets together in order".) The default stacks tensors of equal
  shape along a new axis 0.

One pass of a loader, written out by hand:

::: trace
Five examples with two numbers each, in batches of 2. `order` was drawn at random before.

```python
import torch

data = torch.tensor([[0, 1], [10, 11], [20, 21],
                     [30, 31], [40, 41]])
order = [3, 0, 4, 1, 2]
for start in range(0, len(order), 2):
    picked = order[start:start + 2]  #? picked
    examples = [data[i] for i in picked]
    batch = torch.stack(examples)  #? batch.shape
```

The last batch is smaller, because 5 examples do not fill three batches of 2. `drop_last=True` leaves it out. The
`stack` in the last line is what the default `collate_fn` does.
:::

Now give the loader examples of different lengths:

```python run
import torch
from torch.utils.data import DataLoader, Dataset

class Countdown(Dataset):
    """Example i is the sequence i + 1, i, ..., 1. Nothing is stored."""
    def __init__(self, n):
        self.n = n
    def __len__(self):
        return self.n
    def __getitem__(self, i):
        return torch.arange(i + 1, 0, -1)

data = Countdown(6)
print(len(data), data[3])
try:
    next(iter(DataLoader(data, batch_size=3)))
except RuntimeError as error:
    print("error:", error)

def as_list(examples):       # a collate_fn that leaves the examples as they are
    return examples

for batch in DataLoader(data, batch_size=3, shuffle=True, collate_fn=as_list):
    print([len(e) for e in batch])
```

::: quiz
A dataset returns sequences of different lengths, and `DataLoader(data, batch_size=8)` stops with "stack expects each
tensor to be equal size". The batches should be as small as possible. Where does the repair belong?

- [ ] In `__getitem__`: fill every example up to the longest length in the whole dataset :: That runs. But a dataset sees one example at a time and cannot know who else will be in the batch. How large does every batch become?
- [ ] In the training loop, right after the batch arrives :: Follow the error: is there a batch that arrives?
- [x] In a `collate_fn` that is passed to the loader :: It is the first place where all examples of one batch are together, so it can fill them up to the longest of these 8.
- [ ] In the loader, with `drop_last=True` :: That drops an incomplete last batch. What stops the program here is the length of the examples, not their number.
:::

## Padding, and the mask that must travel with it

A tensor is a block, so all its rows have the same length. Filling the short ones is called **padding**, and the usual
length to fill up to is that of the longest sequence **in this batch**. The items of a sequence are often called
**tokens**. Three sequences of tokens:

```text
sequences         padded, shape (3, 4)         mask, shape (3, 4)

 7 0                7  0  .  .                  T  T  F  F          length 2
 3 9 0 2            3  9  0  2                  T  T  T  T          length 4
 5                  5  .  .  .                  T  F  F  F          length 1

                    0  1  2  3   <- position
```

The dots are filled with some number, often 0. But 0 is also a token in two of these sequences, so the padding cannot be
recognised by its value. The information must be kept separately, in one of two forms: the **lengths**, shape (batch,),
or a **mask**, shape (batch, time), which is True where a cell is real, that is, not padding. The mask follows from the
lengths: every row of it compares its positions 0, 1, 2, 3 with one number, its own length, and "every position with
every length" is a job for broadcasting.

::: hand show=lengths,tokens,real
`tokens` is a padded batch of three sequences, one per row. The padding stands on the right, `lengths` holds the true
lengths, and 0 is used both as a real token and as filling. `real` has the same shape and at the start all of its cells
are True (T). Click every cell of `real` that has to become False because the cell is padding, in reading order: upper
rows first, and from left to right within a row. You are finished when no such cell is left.

```python
import torch

lengths = torch.tensor([2, 4, 1])
tokens = torch.tensor([[5, 0, 0, 0], [3, 0, 7, 2], [0, 0, 0, 0]])
real = torch.ones(3, 4, dtype=torch.bool)
for i in range(3):
    for t in range(4):
        if t >= int(lengths[i]):
            real[i, t] = False  #! pick real[i, t]
```

A cell is real when its position is smaller than the length of its row: with length 2, positions 0 and 1. The last
row is all zeros, and its first zero is a real token.
:::

Two conventions to check before you use someone else's code. The gym writes True for "real", and some library functions
want True for "ignore this": then pass `~mask`. And padding may stand on the **left** as well, which is common when a
model generates text, because the last column then holds a real token in every row.

## Where padding does harm, and the repair

Anything that works on one position at a time does not mind padding: it computes a few useless vectors, and nobody reads
them. The harm is done where positions are **combined**. Four places, with the sequence 4, 6 in a row of length 4:

| you want | without the mask | the repair |
|---|---|---|
| the mean | (4 + 6 + 0 + 0) / 4 = 2.5 | set padded cells to 0, add up, divide by the **count of real cells**: 10 / 2 = 5 |
| the maximum | right here, but wrong for -5, -2: the filling 0 wins | replace padded cells by **minus infinity** first |
| the last vector | position 3, which is filling | the position of the last real cell, one per row |
| the loss | padded positions are scored like real ones | one loss per position, padded ones left out, divide by the **number of real ones** |

Layers that mix positions, such as attention, need the mask as well; the lesson "Heads and masks" is about that.

Why minus infinity for a maximum and not 0? The replacement must be a number that **can never win**. For a sum that
number is 0, because adding it changes nothing. For a maximum it is `-inf`, for a minimum `+inf`.

::: trace shade=x[mask]
The real cells are filled. Row 2 is an empty sequence. Watch what each maximum picks.

```python
import torch

x = torch.tensor([[-5., -2., 0., 0.], [3., 8., 4., 0.],
                  [0., 0., 0., 0.]])
mask = torch.tensor([[True, True, False, False],
                     [True, True, True, False],
                     [False, False, False, False]])
wrong = x.amax(dim=1)  #? wrong[0]
filled = x.masked_fill(~mask, float("-inf"))
best = filled.amax(dim=1)  #? best[0]
count = mask.sum(dim=1)  #? count
safe = best.masked_fill(count == 0, 0.0)
```

An empty row has no maximum, so `-inf` came out, and further on it can turn into nan. Such a row needs an answer that
**you** choose, here 0. The mean has the same problem: its count is 0, and 0 / 0 is nan.
:::

::: quiz
`x` has shape (32, 50): 32 sequences of positive numbers with lengths between 10 and 40, filled up with zeros on the
right. Which of these is right without a mask?

- [ ] `x.mean(dim=1)` :: The sum in it is right. By what is it divided, and by what should it be?
- [x] `x.sum(dim=1)` :: Adding zeros changes nothing. With another filling value even this would be wrong.
- [ ] `x.amin(dim=1)` :: All real numbers are above 0. What is the smallest number in a row that contains filling?
- [ ] `x[:, -1]` :: That is position 49. Which of the 32 sequences is long enough to have a real number there?
:::

## The loss: divide by what you kept

A model that predicts something at every position returns one loss per position, shape (batch, time). The filling has
losses too, and they mean nothing. Setting them to 0 is half of the repair.

::: predict
`losses` holds one loss per position for two sequences of lengths 2 and 1. What are the two lines?

```python
import torch

losses = torch.tensor([[2.0, 4.0, 9.0], [6.0, 9.0, 9.0]])
mask = torch.tensor([[True, True, False], [True, False, False]])
kept = losses * mask
print(kept.mean().item())
print((kept.sum() / mask.sum()).item())
```

The real losses are 2, 4 and 6, and their mean is 4.0. `kept.mean()` divides the same 12 by all 6 cells and prints 2.0.
With that version the loss gets smaller when a batch contains more padding, and so do the gradients, although the model
is no better.
:::

4.0 is the mean **over tokens**. The mean per sequence (3 and 6), averaged over the sequences, is 4.5: there a short
sequence weighs as much as a long one. Both are used. Know which one your code computes, and say it.

## How much is wasted

Padded cells take memory and time like real ones. A batch takes (number of sequences) * (longest length) cells, so one
long sequence makes all the others long.

::: predict
Four sequences are cut into two batches of 2, once in the order given and once sorted by length. How many cells are
there in all, padding included? One line with two numbers.

```python
def cells(lengths):
    total = 0
    for i in range(0, len(lengths), 2):
        batch = lengths[i:i + 2]
        total += len(batch) * max(batch)
    return total

lengths = [2, 9, 3, 8]
print(cells(lengths), cells(sorted(lengths)))
```

As given: 2 * 9 + 2 * 8 = 34. Sorted, the batches are (2, 3) and (8, 9): 2 * 3 + 2 * 9 = 24. There are 22 real tokens,
so 12 cells were wasted at first and 2 after sorting.
:::

Sorting brings neighbours of similar length together. But then the batches are no longer random: training would see all
the short sequences first, and the same neighbours in every pass. The usual compromise is to **shuffle, sort within
blocks** of a few hundred sequences, cut the blocks into batches, and shuffle the batches.

```python run
import torch

g = torch.Generator().manual_seed(0)
lengths = torch.randint(1, 101, (6400,), generator=g)         # 6400 sequences of length 1 to 100

def wasted(order, size=32):
    rows = lengths[order].reshape(-1, size)                   # (batches, size)
    cells = size * rows.amax(dim=1).sum()
    return 1 - (lengths.sum() / cells).item()

shuffled = torch.randperm(6400, generator=g)
blocks = shuffled.reshape(-1, 320)                            # (20, 320)
inside = lengths[blocks].argsort(dim=1)                       # sort within each block
print(f"shuffled          {wasted(shuffled):.1%} padding")
print(f"sorted in blocks  {wasted(blocks.gather(1, inside).reshape(-1)):.1%} padding")
print(f"sorted            {wasted(lengths.argsort()):.1%} padding")
```

Try blocks of 64 and of 1600.

::: quiz
All training sequences are sorted by length once and cut into batches, and every pass visits these batches in that
order. There is almost no padding left. What is the price?

- [ ] The labels no longer belong to their sequences :: Sorting gives an order of example numbers. The dataset returns sequence i together with label i, whatever the order.
- [ ] No mask is needed, so the code for padded batches fails :: Are the lengths within one batch now equal, or only similar?
- [x] Every pass uses the same batches, and similar sequences are always seen together :: The gradient of a batch should stand for the whole data. Here it stands for the short ones first and for the long ones at the end.
- [ ] Each batch needs more memory than before :: A batch still has the same number of rows, and its longest length can only be that of its own members.
:::

::: note Without any padding
Sequences can also be laid end to end in one long row, with a second tensor that says which sequence each cell belongs
to. Sums and means per sequence are then the mirror of a `gather` (the lesson "Gather and scatter"). Batches of graphs
are usually built like this. It fits less well when a layer wants (batch, time, dim).
:::

## Your turn

::: arrange
A plain list can serve as a dataset, because it has a length and an item number i. Let a loader tell how long the
longest sequence of each batch is.

```python
import torch
from torch.utils.data import DataLoader
def longest(examples):
    lengths = [len(e) for e in examples]
    return max(lengths)
data = [torch.ones(2), torch.ones(5), torch.ones(3)]
loader = DataLoader(data, batch_size=2, collate_fn=longest)
print(list(loader))
```
:::

::: exercise lmod05 complete
A batch need not have a fixed number of sequences. Limit its number of cells instead, and work out what a newcomer
costs.
:::

::: exercise lmod06 write
The vector at the last real position of every sequence, wherever the padding stands. Decide first what a sequence without
any real position will do to your index.
:::

::: explain
A colleague drops the mask from the batch: "I pad with 0, so I can always get it back with `x != 0`." When does that go
wrong, and what should travel with the batch?
---
It goes wrong as soon as 0 is also a real value, for example a token id, a count or a sensor reading. It also goes wrong
after the first layer: the vectors at padded positions are then usually no longer 0, so nothing in them says that they
are padding. The lengths are known when the batch is put together, so that is where the lengths or the mask should be
made, and from there they go wherever positions are combined.
:::

## How to recognise it

Look for a batch of sentences, trajectories, event lists: anything that has "a length". Ask three questions: up to which
length is it filled, who carries the mask, and which lines combine positions? Symptoms of a forgotten mask are results
that change when the same sequence stands in another batch, and a loss that falls when there is more padding. A good test:
compute a result for one sequence alone and again in a batch next to a much longer one. The two must agree.

If all examples have the same shape, you need none of this: the default `collate_fn` stacks them.

You are ready for "Dataset, DataLoader and a Padding collate_fn" (pt08) in the gym.
