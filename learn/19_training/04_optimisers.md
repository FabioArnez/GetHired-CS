+++
id = "mod4"
title = "What an optimiser does with a gradient"
minutes = 50
tier = "core"
requires = ["ten3", "mod2"]
leads_to = ["pt09", "pt10", "pt11"]
summary = "Follow a gradient through momentum, a step size per parameter and weight decay, and say what each one cures."
+++

**After this lesson you can** say what each part of a modern optimiser is there for, work out its first steps by hand,
and explain a learning rate schedule, gradient clipping and parameter groups.

## Start with a guess

A gradient says which way is up, so a step against it should bring the loss down. Guess first; a wrong answer is fine.

::: predict
The loss `5 * x ** 2` is lowest at x = 0, and its gradient is `10 * x`. Plain SGD subtracts `lr` times the gradient. What
does this print?

```python
import torch

x = torch.tensor([1.0], requires_grad=True)
opt = torch.optim.SGD([x], lr=0.3)
for step in range(3):
    opt.zero_grad()
    loss = (5 * x ** 2).sum()
    loss.backward()
    opt.step()
print(round(x.item()))
```

The first step goes from 1 to 1 - 0.3 * 10 = -2: the right direction, but far past the lowest point. There the gradient is
-20, and the next step lands at 4, the one after at -8. Every step points downhill and every step makes the loss larger.
:::

## A valley: steep one way, flat the other

The **plain step** moves every parameter against its gradient. `lr` is the **learning rate**, one number for the whole
model:

```python
with torch.no_grad():     # the update itself must not be recorded by autograd
    p -= lr * p.grad      # in place: the model goes on using the same tensor
```

Take two parameters, x and y, and a loss that is steep in one and flat in the other:

```text
loss = 5 * x**2 + 0.05 * y**2          gradient = (10 * x, 0.1 * y)          start: x = 1, y = 10
```

One step turns x into `x - lr * 10 * x`, which is x times `1 - 10 * lr`. In general, for a loss `c * x**2` **the plain step
multiplies x by `1 - 2 * lr * c`**. If that factor lies between -1 and 1, x shrinks towards 0. Outside, it grows.

| lr | factor for x | x after 10 steps | factor for y | y after 10 steps |
|---|---|---|---|---|
| 0.1 | 0 | 0 | 0.99 | 9.0 |
| 0.19 | -0.9 | 0.35, jumping from side to side | 0.981 | 8.3 |
| 0.2 | -1 | 1, still jumping | 0.98 | 8.2 |
| 0.3 | -2 | 1024 | 0.97 | 7.4 |

The steep direction sets the limit, and the flat one pays for it: even the largest step size that x survives leaves y at
98 percent of its value per step. A real model has millions of directions, some steep and some flat. The cures follow, each
building on the one before.

::: trace labels=p[name] labels=g[name] hide=name
The plain step in this valley, with the step size that x barely survives. Compare the signs of the two gradients.

```python
import torch

name = ["x", "y"]
curve = torch.tensor([10.0, 0.1])
p = torch.tensor([1.0, 10.0])
lr = 0.2
for step in range(3):
    g = curve * p
    p = p - lr * g  #? round(p[0].item(), 2)
```

x jumps between -1 and 1 and gets nowhere: its gradient is 10, then -10, then 10. The gradient of y is small, but it has
the same sign every time. That difference is what the next idea uses.
:::

## Momentum: add up the past

Instead of the latest gradient, follow a **running sum** of gradients in which the past fades. `m` is called the
**momentum**, usually 0.9:

```text
v = m * v + g          v starts at 0 and has the shape of the parameter
p = p - lr * v
```

Opposite signs cancel in this sum, and equal signs add up. The gradients below are those of the valley, with the slowly
changing gradient of y rounded to 1.

::: trace labels=v[name] labels=grads[time,name] hide=name,time
Column x flips its sign, column y does not. Work out both numbers of `v` before each step.

```python
import torch

name = ["x", "y"]
time = ["t=0", "t=1", "t=2", "t=3"]
grads = torch.tensor([[10., 1.], [-10., 1.],
                      [10., 1.], [-10., 1.]])
m = 0.5
v = torch.zeros(2)
for t in range(4):
    v = m * v + grads[t]  #? v
```

The entry of x shrinks to about 6 or 7 in size, and the entry of y grows towards 2. The gradients were 10 to 1, the steps
are now about 3 to 1.
:::

How far does it grow? If the gradient is always g, the sum is `g * (1 + m + m**2 + ...)`, which approaches **`g / (1 - m)`**:
2 g for m = 0.5, and 10 g for m = 0.9. A gradient that flips its sign at every step approaches a size of `g / (1 + m)`. With
m = 0.9 the flat direction moves ten times as fast as before and the steep one half as fast.

::: quiz
SGD with `lr=0.01` and `momentum=0.9` has seen a gradient of 2 for one of its parameters hundreds of times in a row. How far
does that parameter move per step now?

- [ ] 0.02, because `lr` times the gradient is 0.02 :: That is the plain step. What is in the running sum after many equal gradients?
- [x] About 0.2 :: The sum approaches 2 / (1 - 0.9) = 20, and `lr` times 20 is 0.2: ten plain steps in one.
- [ ] It moves further at every step, without a limit :: The sum grows, but each step takes a tenth of it away and adds only 2. At which size do the two balance?
:::

## A step size for every parameter

Momentum helps, but there is still one step size for all. The next idea measures how large the gradients of each single
parameter usually are, and divides by that:

```text
s = b * s + (1 - b) * g**2          a running average of the SQUARED gradient, b = 0.9 to 0.999
p = p - lr * g / (sqrt(s) + eps)    eps, a tiny number such as 1e-8, prevents a division by 0
```

The square is there because only the size counts, not the sign. The root brings the size back to the scale of a gradient.
For x the gradients are 10 and -10, so `s` is about 100, its root 10, and the step is `lr * 10 / 10`. For y the root is
about 1 and the step is `lr * 1 / 1`. **Steep and flat directions now move at a similar speed, about `lr` per step.**

This is RMSprop. Its predecessor Adagrad added all squares up instead of averaging them. Such a total never falls, so its
steps become shorter and shorter. An average forgets.

## An average that starts at 0 is too small

Look at the first values of `s` with b = 0.9, when every squared gradient is 100:

| step | average | share of real values, `1 - 0.9 ** step` | average / share |
|---|---|---|---|
| 1 | 0.9 * 0 + 0.1 * 100 = 10 | 0.1 | 100 |
| 2 | 0.9 * 10 + 0.1 * 100 = 19 | 0.19 | 100 |
| 3 | 0.9 * 19 + 0.1 * 100 = 27.1 | 0.271 | 100 |

The start value 0 still has a weight of 0.9 after one step and of 0.81 after two. Dividing by the share that comes from
real values repairs this. It is called **bias correction**, and it matters at the start only: for large step numbers the
share is close to 1.

::: predict
A running average with b = 0.5 starts at 0 and sees the values 6 and 9. The last line applies bias correction. What are the
two lines?

```python
average = 0.0
for value in [6.0, 9.0]:
    average = 0.5 * average + 0.5 * value
print(average)
print(average / (1 - 0.5 ** 2))
```

The average goes from 0 to 3 to 6.0. In it the 6 has the weight 1/4, the 9 has 1/2, and the 0 from the start still has 1/4.
Dividing by 3/4 takes the 0 out: 8.0, an average of 6 and 9 in which the newer value counts twice.
:::

**Adam** puts the pieces together: a running average of the gradient, a running average of its square, bias correction for
both, and the first divided by the root of the second. The first average is momentum again, but as an average it has the
size of one gradient, while the sum in `torch.optim.SGD` grows to several. Adam's first step for our two gradients, with
the usual 0.9 and 0.999:

| | x, gradient 10 | y, gradient 1 |
|---|---|---|
| average of the gradient | 0.1 * 10 = 1 | 0.1 |
| corrected, divided by 0.1 | 10 | 1 |
| average of the square | 0.001 * 100 = 0.1 | 0.001 |
| corrected, divided by 0.001 | 100 | 1 |
| step | lr * 10 / 10 = lr | lr * 1 / 1 = lr |

::: quiz
Adam with `lr=0.001` takes its very first step. Parameter A has the gradient 1000, parameter B the gradient 0.001. How far do
they move?

- [ ] A moves by 1 and B by 0.000001 :: That is `lr` times the gradient, the plain step. Adam divides that by something first.
- [ ] A moves less than B, because it is divided by a larger number :: The divisor of A is larger, but so is the number that is divided. What is the ratio?
- [x] Both move by about 0.001 :: After bias correction the average is the gradient and the root is its size. The ratio is 1 or -1, so `lr` is the length of the step.
- [ ] Hardly at all, because both averages start at 0 :: Bias correction removes that effect, and it is strongest at the first step.
:::

Now all of them in the valley:

```python run
import torch

def after(make, steps=50):
    p = torch.tensor([1.0, 10.0], requires_grad=True)
    opt = make([p])
    for _ in range(steps):
        opt.zero_grad()
        loss = 5 * p[0] ** 2 + 0.05 * p[1] ** 2
        loss.backward()
        opt.step()
    x, y = p.tolist()
    return f"x = {x:7.3f}   y = {y:7.3f}   loss = {5 * x**2 + 0.05 * y**2:.4f}"

print("plain    ", after(lambda ps: torch.optim.SGD(ps, lr=0.19)))
print("momentum ", after(lambda ps: torch.optim.SGD(ps, lr=0.19, momentum=0.8)))
print("RMSprop  ", after(lambda ps: torch.optim.RMSprop(ps, lr=0.3, alpha=0.9)))
print("Adam     ", after(lambda ps: torch.optim.Adam(ps, lr=0.3)))
```

Change the plain step to `lr=0.21` and look at x. Then give momentum the same 0.21: the sum also damps the jumps of x.

## Weight decay: pull towards 0

**Weight decay** pulls every weight a little towards 0 at each step, so that a weight stays large only if the data keep
pushing it, and less of the noise in the data is learned. There are two ways to write it:

```text
added to the gradient      g = g + wd * p,  then the step
shrunk directly            p = p * (1 - lr * wd),  then the step with the gradient of the data alone
```

For the plain step they are the same: `p - lr * (g + wd * p)` is `p * (1 - lr * wd) - lr * g`. When the step is divided by
the root, they differ, because a pull that was added to the gradient is divided too. Take two weights that are
both 10, with `lr = 0.1` and `wd = 0.01`, so that the pull is 0.01 * 10 = 0.1:

| weight | gradient from the data | root | moved by the pull, if added to the gradient | if shrunk directly |
|---|---|---|---|---|
| quiet | 0 | 0.1, the pull itself | 0.1 * 0.1 / 0.1 = 0.1 | 0.1 * 0.1 = 0.01 |
| noisy | 10, -10, 10, ... | about 10 | 0.1 * 0.1 / 10 = 0.001 | 0.1 * 0.1 = 0.01 |

Added to the gradient, the same setting pulls one weight a hundred times harder than the other. Shrunk directly, equal
weights shrink equally. That version is **AdamW**, and it is the usual choice for transformers. In PyTorch,
`weight_decay=` means "added to the gradient" in `SGD` and `Adam`, and "directly" in `AdamW`.

::: quiz
Adam divides each step by the usual size of that parameter's gradients. To keep the weights small, someone adds `0.01 * w` to
the gradient of every weight. Weights A and B are both 10; the data give A large gradients of changing sign, and B tiny
ones. Which weight is pulled harder towards 0?

- [ ] A, because its steps are larger :: The steps of Adam have a similar length for all parameters. Which part of the step of A comes from the 0.01 * w?
- [ ] Both equally, because both are 10 :: The added term is equal, 0.1 for both. But something still happens to it before the step.
- [ ] Neither, because the division removes the added term :: Division rescales the whole gradient, it takes no part of it away.
- [x] B, because its gradient is divided by a small number :: The pull is divided together with the gradient, so weights with large gradients hardly feel it. AdamW avoids this by shrinking the weights directly.
:::

## Around the step: schedule, clipping, groups

**A schedule changes `lr` over time.** It multiplies the base learning rate by a factor that depends on the step number:

```text
step           0      1      2      3      4  ...  999      1000 ...
factor       0.25    0.5   0.75     1      1        1        0.1
             warm-up                hold                     fall
```

- **Warm-up, because the start is unreliable.** The running averages rest on a few gradients, and yet Adam takes steps of
  full length from the first one on.
- **A fall at the end, because batches are noisy.** Near the lowest point the true gradient is almost 0, and what is
  left is the difference between one batch and the next. Long steps keep jumping around that point; short ones settle.

An optimiser keeps its settings in `opt.param_groups`, a list of dicts. A schedule writes a new `"lr"` into them. The
classes in `torch.optim.lr_scheduler` do that when you call `scheduler.step()`, after `opt.step()`.

**Clipping limits one bad batch.** A single strange batch can give a gradient a hundred times longer than usual, and one
such step can ruin a model. So take all gradients of all parameters as one long list of numbers and compute its length, the
root of the sum of squares. If it is above a limit, multiply **every** gradient by limit / length. One factor for all keeps
the direction. Clipping each number on its own does not: with a limit of 5, (30, 4) would become (5, 4). Clip after
`backward()` and before `opt.step()`.

::: predict
Two parameters, one gradient each, and a limit of 5 on the length of the whole gradient. What are the two lines?

```python
import torch

a = torch.tensor([0.0], requires_grad=True)
b = torch.tensor([0.0], requires_grad=True)
a.grad = torch.tensor([6.0])
b.grad = torch.tensor([8.0])
torch.nn.utils.clip_grad_norm_([a, b], max_norm=5.0)
print(round(a.grad.item(), 2))
print(round(b.grad.item(), 2))
```

The length is sqrt(36 + 64) = 10, twice the limit, so both gradients are multiplied by 1/2: 3.0 and 4.0. If you answered 5.0
twice, you clipped each gradient on its own, and 6 to 8 became 1 to 1.
:::

**Parameter groups have settings of their own.** Instead of a list of parameters, an optimiser accepts a list of dicts:

```python
opt = torch.optim.AdamW([
    {"params": [matrix], "weight_decay": 0.1},
    {"params": [offset], "weight_decay": 0.0},
], lr=0.001)              # a setting that a group does not name comes from here
```

The usual rule: the weight matrices get weight decay; biases and the scales and shifts of normalisation layers do not, and
often the embeddings do not either. "Small unless the data insist" is a sensible wish for a matrix, but a normalisation
scale pulled to 0 switches its signal off. Groups can also give a pretrained part a smaller learning rate than a new one.

## What it costs

With n parameters, every step takes O(n) time, usually little compared with the backward pass. The memory matters more: the
plain step keeps nothing, momentum keeps n numbers, Adam keeps 2 n. For 7 billion parameters in `float32` that is 56 GB, on
top of the parameters and their gradients.

## Your turn

::: arrange
The gradient is always -12, and the learning rate falls: 1, then 1/2, 1/3 and 1/4. Print where the parameter ends up.

```python
import torch
p = torch.tensor([0.0], requires_grad=True)
opt = torch.optim.SGD([p], lr=1.0)
for step in range(4):
    opt.param_groups[0]["lr"] = 1.0 / (step + 1)
    opt.zero_grad()
    loss = (-12 * p).sum()
    loss.backward()
    opt.step()
print(round(p.item(), 2))
```
:::

::: exercise lmod07 complete
Adagrad, the predecessor of RMSprop. Fill in what it remembers and how it steps. Both have to change tensors that belong
to the caller.
:::

::: exercise lmod08 write
Lion goes one step further than dividing by the size: it keeps nothing but the sign. The task describes it in words. Find the
order in which things have to happen.
:::

::: explain
A loss is steep in one direction and flat in another. Why does no single step size suit both, and how do momentum and a
division by the root of the average squared gradient each help?
---
The steep direction limits the step size, because a larger one jumps over the lowest point and further away each time; with
that step size the flat direction crawls. Momentum adds up past gradients: those of the steep direction flip their sign and
cancel, those of the flat one agree and add up, with a momentum of 0.9 to as much as ten times the gradient. Dividing by
the root gives each parameter a step size of its own, so that both move by about `lr` per step.
:::

## How to recognise it

Read an optimiser by asking three questions: what does it remember, what does it divide by, and where does the weight decay
enter? The symptoms of bad training point to the same parts. A loss that grows from the first steps: `lr` too large, or no
warm-up. A sudden jump after a calm stretch: a bad batch, so look at the length of the gradient and clip. A loss that shakes
and falls no further: let `lr` fall. No optimiser repairs a wrong gradient, though. If the loss does not move at all, check
that the gradients arrive before you change the settings.

You are ready for the gym. "Optimisers from Scratch: SGD with Momentum, Adam, AdamW" (pt09) turns the tables of this lesson
into code, "Warm-up + Cosine Schedule and Gradient Clipping" (pt10) builds the usual schedule and the clipping of the whole
gradient, and "Parameter Groups: No-Decay Sets, LR Multipliers, Freezing" (pt11) sorts the parameters of any model into
groups.
