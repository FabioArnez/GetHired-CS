+++
id = "mod5"
title = "Losses and normalisation from the formula"
minutes = 50
tier = "core"
requires = ["ten1", "vec3", "mod1"]
leads_to = ["pt12", "pt13"]
summary = "Say what a loss function expects and divides by, and which cells share one mean in every normalisation."
+++

**After this lesson you can** say what a classification loss expects and what its "mean" divides by, recognise the
mistakes that run without an error, and name the cells that share one mean in batch, layer and group normalisation.

## Start with a guess

A classifier with two classes returns probabilities. It gives class 0 the probability 1, and class 0 is right. Guess
first; a wrong answer is fine.

::: predict
Class 0 is the right class. What does this print?

```python
import torch
import torch.nn.functional as F

probabilities = torch.tensor([[1.0, 0.0]])
loss = F.cross_entropy(probabilities, torch.tensor([0]))
print(loss.item() < 0.01)
```

The loss of a perfect prediction should be 0, but it is 0.31, so the answer is False. `cross_entropy` does not expect
probabilities. It takes 1 and 0 for raw scores and turns them into probabilities itself, which gives 0.73 and 0.27.
Nothing warns you: any two numbers are valid raw scores.
:::

## One value of a classification loss, by hand

A classifier returns one raw score per class, called a **logit**: any number, larger for a more likely class.
**Softmax** turns the scores into probabilities p: positive, adding up to 1. The loss of one example is then `-log(p of
the right class)`: 0 when the model was certain and right, 0.69 at p = 0.5, 4.6 at p = 0.01. This is the
**cross-entropy**. For the scores 2, 1, 0:

| class | score z | exp(z) | p = exp(z) / 11.11 | -log p |
|---|---|---|---|---|
| 0 | 2 | 7.39 | 0.665 | 0.41 |
| 1 | 1 | 2.72 | 0.245 | 1.41 |
| 2 | 0 | 1.00 | 0.090 | 2.41 |
| sum | | 11.11 | 1.000 | |

If class 1 is right, the loss is 1.41. Compare the last column with the scores: one step down in score is one step up in
loss. The probability in the middle is a detour, and a dangerous one. With a score difference of 1000, the small p is
stored as 0 and its log is `-inf`, although the answer is an ordinary number, 1000 (see the lesson "Numbers too large,
too small, too close"). That is why PyTorch's losses take the scores and do both steps in one:

| your model returns | one of C classes | yes or no, for each cell |
|---|---|---|
| raw scores (do this) | `F.cross_entropy` | `F.binary_cross_entropy_with_logits` |
| logs of probabilities | `F.nll_loss` | |
| probabilities | | `F.binary_cross_entropy` |

(`nll` stands for negative log-likelihood. In spite of its name, `nll_loss` takes no log: it expects logs.)

**Targets** come in two forms. Class numbers have shape (batch,) and dtype `int64`. Probabilities have the shape of the
scores and a float dtype, and the loss is the average of the last column, weighted by them: for the target 0.5, 0.5, 0 it
is 0.5 * 0.41 + 0.5 * 1.41 = 0.91. In both cases the classes stand on **axis 1**, also when there are more axes:
(batch, classes, time).

## Reduction: what "mean" divides by

Every loss first computes many values and then reduces them. `reduction="none"` hands you the values, `"sum"` adds them
up, and `"mean"`, the default, divides the sum by their number. How many there are depends on the loss:

::: predict
Two examples with three scores each. What are the two shapes?

```python
import torch
import torch.nn.functional as F

scores = torch.zeros(2, 3)
classes = torch.tensor([0, 2])      # one class number per example
yes_no = torch.zeros(2, 3)          # three yes-or-no labels per example
a = F.cross_entropy(scores, classes, reduction="none")
b = F.binary_cross_entropy_with_logits(scores, yes_no, reduction="none")
print(tuple(a.shape))
print(tuple(b.shape))
```

Cross-entropy uses all three scores of a row for one answer, so there is one loss per example: (2,). The binary loss
answers one question per cell: (2, 3). So "mean" divides by 2 in the first case and by 6 in the second.
:::

| case | "mean" divides by |
|---|---|
| class numbers | the number of targets; those equal to `ignore_index` (-100 unless you change it) are not counted |
| class numbers, with a weight per class | the **sum of the weights** that were used |
| binary losses, `F.mse_loss` | the number of all cells |

If some values must not count, or count more, take `reduction="none"`, multiply by a mask or a weight, and divide the sum
by the sum of the mask or the weights. A plain `.mean()` would divide by all cells, masked ones included.

## Mistakes that raise no error

| mistake | what you see |
|---|---|
| softmax in the model, then `cross_entropy` | the loss cannot go below log(1 + (C - 1) / e): 0.31 for 2 classes, 1.46 for 10 |
| sigmoid in the model, then the binary loss "with logits" | the same: at best 0.31 for a yes and 0.69 for a no |
| raw scores into `nll_loss` | a negative loss that falls without end |
| prediction (n, 1) minus target (n,), squared by hand | (n, n) differences; the model learns to return the mean |

The last one is broadcasting. `F.mse_loss` prints a warning and goes on; the binary loss with logits refuses. The first
one is easy to miss, because the model still learns something:

```python run
import torch
import torch.nn.functional as F

y = torch.tensor([1])                                # class 1 is right, the model prefers class 0
for score in (0.0, 2.0, 10.0, 1000.0):
    z = torch.tensor([[score, 0.0, 0.0]])            # (1, 3)
    p = z.softmax(dim=1)
    good = F.cross_entropy(z, y).item()
    detour = -p.log()[0, y[0]].item()
    twice = F.cross_entropy(p, y).item()
    print(f"score {score:4.0f}: loss {good:7.2f}, via p {detour:7.2f}, softmax twice {twice:.2f}")
```

With softmax applied twice, the loss hardly notices how wrong the model is, so its gradient is tiny. Set `y` to class 0
and look at the floor. One more check: before training, the loss of a classifier should be near log(C), 2.30 for 10
classes.

::: quiz
A classifier for 10 classes starts at a loss of 2.30. The loss falls to about 1.47 and stays there, although nearly all
training examples are classified correctly. What is the most likely cause?

- [ ] The loss is summed over the batch and not averaged :: Then the first value would be 2.30 times the batch size. What does the start at log(10) tell you?
- [x] The model ends in a softmax, and `cross_entropy` applies another one :: Probabilities lie between 0 and 1. Read as scores, the best case is one 1 and nine 0s, with the loss log(1 + 9 / e) = 1.46.
- [ ] The scores are so large that the loss overflows :: Then you would see `inf` or `nan`. A loss that stops at a fixed value has met a floor. Which inputs give it one?
- [ ] The targets are class numbers, and they should be probabilities :: `cross_entropy` takes both forms, and both can reach 0 when the scores are right.
:::

## Normalisation: always the same formula

While a network trains, the numbers inside it can drift to other sizes. A normalisation layer brings them back to a fixed
size before the next layer sees them:

```text
y = (x - mean) / sqrt(variance + eps) * scale + shift
```

- **mean** and **variance** are computed from a group of cells of `x`. The variance divides by the number of cells n;
  `x.var()` in PyTorch divides by n - 1 unless you pass `correction=0`.
- **eps**, for example 1e-5, stands inside the root and prevents a division by 0 when all numbers of a group are equal.
- **scale** and **shift** are parameters, usually one of each per feature or channel. They start at 1 and 0, and they
  allow the network to learn another size where that is better.

So there is one question left: **which cells share one mean?** Below are two images with 4 channels. Every row is a
channel, and its 4 pixels (height and width) are written in one line. Cells with the same letter share a mean:

```text
            batch norm              layer norm              group norm, 2 groups
            image 0    image 1      image 0    image 1      image 0    image 1
channel 0   A A A A    A A A A      A A A A    B B B B      A A A A    C C C C
channel 1   B B B B    B B B B      A A A A    B B B B      A A A A    C C C C
channel 2   C C C C    C C C C      A A A A    B B B B      B B B B    D D D D
channel 3   D D D D    D D D D      A A A A    B B B B      B B B B    D D D D

means       one per channel         one per image           one per image and group
```

In words, for both kinds of batches:

| | images (batch, channels, height, width) | sequences (batch, time, features) |
|---|---|---|
| **batch norm** | over batch, height and width: shape (channels,) | over batch and time: shape (features,) |
| **layer norm** | over one whole image: shape (batch,) | over the features of one position: shape (batch, time) |
| **group norm** | over one group of channels in one image: (batch, groups) | rarely used |

**RMS norm** takes the same cells as layer norm, but it leaves out the mean and the shift: it divides by the root of the
mean square. For 3, 4, 0, 0 the mean square is 25 / 4, its root is 2.5, and the result is 1.2, 1.6, 0, 0.

::: hand show=a,b,now,cells labels=a[time,feature] labels=b[time,feature]
A batch of two sequences has the shape (batch 2, time 3, features 2). It is drawn as two grids: `a` is example 0 and `b`
is example 1, with a row for every time step and a column for every feature. Take the cell in row 1, column 0 of `a`.
First click the cells that share its mean in **layer norm** (each position by itself, over its features). Then click the
cells that share its mean in **batch norm** (each feature by itself, over all examples and time steps). The cell itself
belongs to both. Click in reading order: `a` before `b`, upper rows first, from left to right. `now` says which of the
two is due, and `cells` collects the numbers you clicked for it. You are finished after both.

```python
import torch

time, feature = ["t0", "t1", "t2"], ["f0", "f1"]
a = torch.tensor([[1, 5], [2, 8], [3, 5]])
b = torch.tensor([[4, 6], [6, 0], [2, 6]])
now = "layer norm"
cells = []
for c in range(2):
    cells.append(int(a[1, c]))  #! pick a[1, c]
now = "batch norm"
cells = []
for t in range(3):
    cells.append(int(a[t, 0]))  #! pick a[t, 0]
for t in range(3):
    cells.append(int(b[t, 0]))  #! pick b[t, 0]
```

Layer norm stayed inside one position of one example: the mean of 2 and 8 is 5. Batch norm went through both examples:
the mean of 1, 2, 3, 4, 6, 2 is 3. So under batch norm the result for example 0 depends on who else is in the batch.
:::

::: quiz
A batch of images has shape (16, 32, 8, 8): 16 images, 32 channels, 8 by 8 pixels. How many means does batch norm compute?

- [ ] 16, one for each image :: That is a mean per example. Which axis does the name "batch norm" say it averages over?
- [ ] 512, one for each channel of each image :: Then no mean would run over the batch at all, and every image would be on its own.
- [ ] 2048, one for each channel and pixel :: Each of them would use 16 numbers only. The pixels of a channel are treated alike, so they are averaged over as well.
- [x] 32, one for each channel :: Each mean is made from 16 * 8 * 8 = 1024 cells, and there is one scale and one shift per channel to go with it.
:::

PyTorch finds these axes by position. `nn.BatchNorm1d` and `nn.BatchNorm2d` take **axis 1** as the features, so sequences
must arrive as (batch, features, time). `nn.LayerNorm` averages over the **last** axes, as many as you name:
`nn.LayerNorm(features)` for sequences, `nn.LayerNorm((channels, height, width))` for whole images.

## What follows from the axes

::: predict
Only example 1 is changed. Does the output for example 0 stay the same? Two lines, for layer norm and then batch norm.

```python
import torch
from torch import nn

x = torch.tensor([[1.0, 2.0, 3.0], [4.0, 6.0, 8.0]])
other = torch.tensor([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]])
for norm in (nn.LayerNorm(3), nn.BatchNorm1d(3)):
    print(torch.equal(norm(x)[0], norm(other)[0]))
```

Layer norm uses the three numbers of example 0 and nothing else: True. For batch norm, example 0 lay below the mean of
every column at first and above it afterwards, so its output went from -1 to 1: False.
:::

In use, a model often gets a single example, and its answer should not depend on the rest of a batch. So batch norm keeps
a **running mean** and a **running variance** per feature, as buffers. In training mode it normalises with the batch, and
moves the stored values a part of the way towards those of the batch. That part is called `momentum`, 0.1 by default.
After `eval()` it normalises with the stored values and leaves them alone.

::: trace hide=norm
One feature, a batch of two examples, and a momentum of 0.5. The stored mean starts at 0.

```python
import torch
from torch import nn

norm = nn.BatchNorm1d(1, momentum=0.5, affine=False)
x = torch.tensor([[2.0], [6.0]])
y = norm(x)  #? round(float(y[0]), 2)
stored = norm.running_mean.clone()  #? stored
norm.eval()
z = norm(x)  #? z[0]
alone = norm(x[:1])
```

In training mode the mean was 4, that of the batch, and 2 became -1. The stored mean moved half of the way from 0 to 4.
After `eval()` the 2 is compared with the stored 2 and becomes 0, in a batch or alone.
:::

The normalisations that stay within one example store nothing and do the same in both modes. So the usual choice is batch
norm for image networks with large batches, group norm for images when the batches are small, and layer norm or RMS norm
for sequences.

## Your turn

::: arrange
Print one loss per example: the squared error of every cell, averaged over the outputs of that example.

```python
import torch
import torch.nn.functional as F
pred = torch.tensor([[1.0, 2.0], [0.0, 5.0]])
target = torch.tensor([[1.0, 4.0], [3.0, 1.0]])
per_cell = F.mse_loss(pred, target, reduction="none")
per_example = per_cell.mean(dim=1)
print(per_example.tolist())
```
:::

::: exercise lmod09 complete
Whenever you can write down a probability for what was observed, its negative log is a loss. Here the observations are
counts. Take care with what the weighted mean divides by.
:::

::: exercise lmod10 write
Group normalisation for signals of shape (batch, channels, length). Count the means before you write the first line.
:::

::: explain
Transformers normalise the features of each position by themselves (layer norm or RMS norm) and not over the batch. Give
two reasons why batch norm would be awkward for batches of sentences.
---
Sentences differ in length, so a mean over batch and time would include padding, or would need the mask. The output for a
sentence would also depend on the other sentences in its batch. And in use, batch norm switches to stored statistics that
may not fit the text at hand, while a norm over the features of one position works the same in training and in use.
:::

## How to recognise it

For a loss, ask what goes in (scores, logs or probabilities) and what the mean divides by. For a normalisation, ask which
cells share a mean, and write down the shape of the means before any code. If results change with the batch size, or are
good in training and poor in use, look for a batch norm and a missing `eval()`.

In the gym, "Losses from Scratch" (pt12) asks for four losses that stay right for extreme scores, and "Normalisation
Layers: LayerNorm, RMSNorm, BatchNorm1d" (pt13) for three layers that agree with PyTorch's.
