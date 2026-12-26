+++
id = "mod2"
title = "The training loop, line by line"
minutes = 50
tier = "core"
requires = ["mod1"]
leads_to = ["pt07"]
summary = "Say what each of the five lines changes, trace a symptom back to a line, and report averages that are exact."
+++

**After this lesson you can** write the five lines of a training step and say what each one changes, find the faulty line
from a symptom, switch correctly between training and evaluation, and report an average loss that is exact.

## Start with a guess

One trainable number, one loss, one backward pass and one step of an optimiser with step size 1. Guess first; a wrong
answer is fine.

::: predict
What are the two lines?

```python
import torch

w = torch.tensor(1.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=1.0)
loss = 3 * w
loss.backward()
print(w.item())
opt.step()
print(w.item())
```

`backward` computes the gradient, 3, and stores it in `w.grad`. It does not touch `w`, which is still 1.0. Only `step`
moves the number: 1 - 1.0 * 3 = -2.0.
:::

## Five lines, five effects

A **batch** is a group of examples that is handled at once: `x` with shape (batch, features) and the right answers `y`.
`loss_fn` compares the answers of the model with `y` and returns one number, small when they are close. One training step on
one batch is five lines:

```python
opt.zero_grad()              # clear
pred = model(x)              # forward
loss = loss_fn(pred, y)      # loss
loss.backward()              # backward
opt.step()                   # step
```

Each line changes one thing, and the next one relies on it:

| line | reads | changes |
|---|---|---|
| **clear** | | every `.grad` is emptied (set to `None`) |
| **forward** | the parameters, `x` | autograd writes a record of how `pred` was made |
| **loss** | `pred`, `y` | the record gets longer and ends in a single number |
| **backward** | the record | **adds** to every `.grad`, then frees what the record had kept |
| **step** | every `.grad` | the parameters |

The optimiser never sees the loss, and `backward` never sees the optimiser. They meet in one place only: the `.grad` of the
parameters.

::: trace hide=opt
A model with a single parameter should learn that `y` is 3 times `x`. The gradient of this loss is `4 * (w - 3)`. Before
each stop, say which of the three numbers `loss`, `w.grad` and `w` the line changes.

```python
import torch
import torch.nn as nn

class Slope(nn.Module):
    def __init__(self):
        super().__init__()
        self.w = nn.Parameter(torch.tensor(1.0))

    def forward(self, x):
        return self.w * x

model = Slope()
w = model.w
opt = torch.optim.SGD(model.parameters(), lr=0.125)
x = torch.tensor([1.0, 1.0, 2.0])
y = torch.tensor([3.0, 3.0, 6.0])
for step in range(2):
    opt.zero_grad()
    pred = model(x)
    loss = ((pred - y) ** 2).mean()
    loss.backward()  #? w.grad.item()
    opt.step()  #? w.item()
```

The distance to 3 went from 2 to 1 to 0.5. At the start of the second round `.grad` was emptied before `backward` wrote -4
into it. Without that line it would have held -8 - 4 = -12, and `w` would have jumped from 2 to 3.5, past its goal.
:::

`clear` may stand anywhere after a `step` and before the next `backward`: at the top of the round or at its end. Every other
line has one place only.

## From the symptom to the line

A misplaced line rarely raises an error. You have to read the behaviour:

| what you see | where to look |
|---|---|
| the loss of a fixed batch is the same number in every round | nothing moves: no `step`, no gradient left when it runs, or an optimiser that was given other parameters |
| the loss falls, rises, falls again, and never settles | the gradients of all rounds are added up, or the step size is too large |
| one layer never changes and its `.grad` is `None` | it is not used in `forward`, or a `detach` or `no_grad` cuts it off |
| "Trying to backward through the graph a second time" | two calls of `backward` for one forward pass, or a tensor from an earlier round that still carries its record |
| with plain gradient descent, progress as if the step size were doubled | `step` is called twice per round |
| memory use grows round after round | something keeps the records of old rounds: see below |

The lesson "What autograd records" steps through the second row. The third row is not always a bug: a layer that you froze on
purpose looks the same.

::: quiz
What does this order of the lines do?

```python
pred = model(x)
loss = loss_fn(pred, y)
loss.backward()
opt.zero_grad()
opt.step()
```

- [ ] It trains as usual, because the gradients are cleared once per round :: Once per round is right. But look at what `step` reads, and at what is left there when it runs.
- [ ] The gradients of all rounds add up :: They would if nothing cleared them. Here they are cleared in every round.
- [x] The parameters never change :: The gradients are thrown away before anyone uses them. `step` skips a parameter whose `.grad` is `None`, without an error.
- [ ] It raises an error, because `step` finds no gradients :: A missing gradient is allowed, for example for a layer that was not used. The optimiser passes over it in silence.
:::

## Two switches: the mode and the recording

Two things differ between training and evaluation, and each has a switch of its own.

**The mode.** `model.train()` and `model.eval()` set a flag on every registered layer. Most layers ignore it. The two kinds
that matter most do not:

| layer | in training mode | in evaluation mode |
|---|---|---|
| dropout with chance p | sets each value to 0 with chance p and divides the others by 1 - p | passes everything on unchanged |
| batch normalisation | uses the mean and variance of **this batch**, and updates its running averages | uses the running averages and leaves them alone |

**The recording.** `with torch.no_grad():` tells autograd not to write a record. That saves memory and time. It says nothing
to any layer. In the same way `eval()` says nothing to autograd.

| | recording | inside `no_grad()` |
|---|---|---|
| **`train()`** | a training step | dropout still drops, and the running averages still move |
| **`eval()`** | right numbers, but memory is spent on a record | **evaluation** |

All four combinations, with a layer that has a running average (`model.train(False)` is the same as `model.eval()`):

```python run
import torch
import torch.nn as nn

torch.manual_seed(0)
model = nn.Sequential(nn.BatchNorm1d(1), nn.Dropout(0.5))
x = torch.randn(6, 1) + 10                          # (batch, features): numbers around 10
print("training mode  recording  output has a record  running mean")
for mode in (True, False):
    for recording in (True, False):
        model.train(mode)
        with torch.set_grad_enabled(recording):     # False: the same as torch.no_grad()
            out = model(x)
        mean = model[0].running_mean.item()
        print(f"{mode!s:14} {recording!s:10} {out.requires_grad!s:20} {mean:.2f}")
```

The third column follows the recording, and the last one moves only in training mode.

The mode stays as it is until somebody changes it, and a new model starts in training mode. So set it at the start of each
phase, and do not rely on what the last phase left behind.

::: predict
Two numbers. With 1000 inputs you may assume that some values are dropped and some are not.

```python
import torch
import torch.nn as nn

torch.manual_seed(0)
drop = nn.Dropout(p=0.5)
x = torch.ones(1000)
with torch.no_grad():
    drop.train()
    print(drop(x).max().item())
    drop.eval()
    print(drop(x).max().item())
```

`no_grad` does not turn dropout off. In training mode the values that survive are divided by 1 - 0.5, so they become 2.0:
that keeps the average the same as without dropout. In evaluation mode everything passes unchanged, 1.0.
:::

## An average that is exact

A loss function usually returns the **mean** over its batch. The last batch is often smaller, so the mean of these means is
not the mean over all examples:

::: predict
Each pair holds the mean loss of a batch and the number of examples in it. What are the two lines?

```python
batches = [(1.0, 4), (1.0, 4), (10.0, 1)]
print(sum(mean for mean, n in batches) / 3)
print(sum(mean * n for mean, n in batches) / 9)
```

The first line gives the single example in the last batch as much say as four others: 12 / 3 = 4.0. Weighted by size it is
(4 + 4 + 10) / 9 = 2.0, the mean over the nine examples.
:::

So: **mean times batch size, add up, divide by the number of examples.** The same holds for accuracy and every other mean.

What you add up matters too. `loss` is a tensor, and it holds on to its record. `backward` frees most of what the record
keeps. But in evaluation there is no `backward`: then `total = total + loss`, or a list of losses, keeps the intermediate
results of **every** batch alive until the memory is full. Store `loss.item()`, a plain Python number, or `loss.detach()`, a
tensor without a record (on a GPU it does not make the program wait).

## Check new code on one tiny batch

Before you train on everything, take about 8 examples and repeat the five lines on them until the loss is close to 0. Even a
small network can memorise 8 examples, random labels included. If yours cannot, look for the mistake in the code, not in the
data or in the size of the model. You know it after two seconds.

```python run
import torch
import torch.nn as nn

torch.manual_seed(0)
x = torch.randn(8, 5)                    # (batch, features)
y = torch.randint(0, 3, (8,))            # (batch,): one of 3 classes, drawn at random
model = nn.Sequential(nn.Linear(5, 32), nn.ReLU(), nn.Linear(32, 3))
loss_fn = nn.CrossEntropyLoss()          # small when the right class has the highest score
opt = torch.optim.SGD(model.parameters(), lr=0.5)
for step in range(201):
    opt.zero_grad()
    loss = loss_fn(model(x), y)
    loss.backward()
    opt.step()
    if step % 40 == 0:
        print(step, round(loss.item(), 3))
```

Look at step 0 as well. A model that gives each of K classes the same chance has a loss of ln(K) here, for 3 classes 1.1. A
fresh model should start near that number. Now break one of the five lines and see what the output looks like.

::: quiz
A new network should tell 5 classes apart. As a first test it is trained on the same 8 examples again and again. The loss
starts at 1.6, and after 500 steps it is still exactly the same number. What do you do next?

- [ ] Collect more examples, because 8 are not enough to learn from :: They are not enough to learn anything general. But this test asks for less: it is enough to memorise them.
- [ ] Make the network larger :: Even a small network can memorise 8 examples. And one that is a little too small would still get part of the way.
- [ ] Search for a mistake in the loss function, because 1.6 is far too high a start :: Blind guessing among 5 classes costs ln(5), which is 1.6. So the start is as it should be. What is odd about the numbers after it?
- [x] Print a parameter before and after `step`, and its `.grad` :: A loss that does not change at all means that no parameter moves. One of the five lines is missing, misplaced, or works on other parameters.
:::

## Reading the curves

An **epoch** is one pass over the training data. After each one, compute the loss on **validation** data, which is never
trained on.

| the curves | what it usually means |
|---|---|
| both fall, then flatten | learning has done what this model, data and step size allow |
| training falls, validation falls and then rises | **overfitting**: the model starts to memorise; keep the version from the lowest point |
| the training loss jumps up and down | a step size that is too large, or very small batches |
| the loss becomes `nan` ("not a number") | a value overflowed, or 0 / 0; one step later the parameters are `nan` too, so look at the rounds before it |

Validation losses wobble, so a single bad epoch is no reason to stop. The usual rule has a **patience**: stop after so many
epochs in a row without a real improvement. Do it by hand once.

::: hand show=val,counted
`val` holds the validation loss after each epoch, epoch 0 first. An epoch **counts** as an improvement if its loss is more
than 0.5 below the loss of the last epoch that counted. Epoch 0 always counts. Training stops as soon as 3 epochs in a row
have not counted. Click the cells of `val` that count, from left to right. You are finished when training has stopped, and
later epochs are never run.

```python
val = [9.0, 7.0, 8.0, 6.7, 6.2, 5.0, 4.8, 4.6, 5.1, 3.0]
counted = []
last = None
waited = 0
for i in range(len(val)):
    if last is None or val[i] < last - 0.5:
        counted.append(val[i])  #! pick val[i]
        last = val[i]
        waited = 0
    else:
        waited += 1
        if waited == 3:
            break
```

6.7 is only 0.3 below 7.0. For 6.2 the comparison is still with 7.0, so it counts. After 5.0 come 4.8, 4.6 and 5.1, none of
them low enough, and training stops. The 3.0 is never reached: that is the price of stopping. The lowest loss that was
seen, 4.6, belongs to an epoch that did not count.
:::

To keep the best version you need a real copy of its parameters: `copy.deepcopy(model.state_dict())`. The state dict itself
holds the live tensors, which go on changing.

## Your turn

::: arrange
One parameter, two batches of one example each. Print the parameter after both steps.

```python
import torch
w = torch.tensor(1.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.25)
for x, y in [(1.0, 3.0), (2.0, 2.0)]:
    opt.zero_grad()
    pred = w * x
    loss = (pred - y) ** 2
    loss.backward()
    opt.step()
print(w.item())
```
:::

::: exercise lmod03 complete
A small record keeper for several metrics. The batches differ in size, and not every metric is reported for every batch.
:::

::: exercise lmod04 write
The rule you followed by hand, as a function: when does training stop, and which epoch do you keep? These are two questions
with two memories.
:::

::: explain
Evaluation code usually calls `model.eval()` and also runs under `torch.no_grad()`. Why is one of them not enough?
---
They switch different things. `eval()` changes how layers behave: dropout stops dropping, and batch normalisation uses its
running averages and leaves them alone. `no_grad()` stops autograd from recording, which saves memory and time. With
`no_grad()` alone the results are random and the running averages still move; with `eval()` alone the numbers are right, but a
record is kept that nobody needs.
:::

## How to recognise it

Whenever training "does not work", go through the five lines and ask of each what it should have changed: print one
`.grad` after `backward`, and one parameter before and after `step`. In an interview, say the effect of each line while you
write it, and offer the check on one tiny batch before anyone asks.

Some lines will be added later: a limit on the gradient goes between `backward` and `step`, a change of the step size after
`step`. The order of the five stays.

In the gym, "The Canonical Training Loop" (pt07) asks for the complete version, for whole epochs of training and evaluation.
