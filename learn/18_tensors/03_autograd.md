+++
id = "ten3"
title = "What autograd records"
minutes = 50
tier = "core"
requires = ["ten1", "vec4"]
leads_to = ["pt04"]
summary = "Say which tensors get a gradient and what will be in it, and keep a step out of the record on purpose."
+++

**After this lesson you can** say which tensors get a `.grad` and what will be in it, keep a step out of the record on
purpose, and read three common error messages about gradients.

## Start with a guess

In the lesson "A gradient by hand, and how to check it" you went backwards through a loss yourself. PyTorch does that
for you. You mark a tensor with `requires_grad=True`, compute a loss, call `backward()` on it, and find the gradient in
the tensor's `.grad`. Guess first; a wrong answer is fine.

::: predict
Two losses are computed from `w`, one after the other. What does this print?

```python
import torch

w = torch.tensor(3.0, requires_grad=True)
(w ** 2).backward()
(5 * w).backward()
print(w.grad.item())
```

The slope of `w ** 2` at 3 is 6, and the slope of `5 * w` is 5. `backward()` **adds** to what `.grad` already holds, so
the answer is 11.0. If you expected 5.0, you expected the second call to replace the first.
:::

## What gets written down

The part of PyTorch that works out gradients is called **autograd**. It has no formula for your loss. It watches the
program run: whenever an operation uses a tensor that requires a gradient, the result gets a `grad_fn`. That is a small
object that knows three things:

- **which rule** leads back through this operation;
- **which values** that rule will need, and it keeps them alive;
- **which steps came before**, so that the walk can go on.

All these objects together are the **record** (other texts say "graph"). Here it is for x = 3, y = 1 and w = 2, where
only `w` was made with `requires_grad=True`:

```text
code                          grad_fn of the result      kept for the way back
pred  = w * x        =  6     MulBackward0               x = 3
error = pred - y     =  5     SubBackward0               nothing from w, x or y
loss  = error ** 2   = 25     PowBackward0               error = 5
```

`loss.backward()` starts at the end with the number 1 (the loss moves by 1 when the loss moves by 1) and goes back one
step at a time. Every step multiplies by its local rule:

```text
start                                    1
PowBackward0     1 * (2 * error)  =     10
SubBackward0    10 * 1            =     10
MulBackward0    10 * x            =     30     added into w.grad
```

The walk ends at `w`, because no recorded operation made it. Such a tensor is a **leaf**. A leaf that requires a
gradient is where the result is stored: 30 is added into `w.grad`. The tensors in between (`pred`, `error`) are passed
through, and their gradients are thrown away. `x` and `y` never asked for one. (Tensors of integers cannot ask: they
cannot be moved a little.)

The record is an ordinary object, and you can walk along it yourself:

```python run
import torch

x, y = torch.tensor(3.0), torch.tensor(1.0)
w = torch.tensor(2.0, requires_grad=True)
loss = (w * x - y) ** 2

step = loss.grad_fn
while step.next_functions:
    print(step.name())
    step = step.next_functions[0][0]    # the step before this one
print(step.name().split("::")[-1], "for a leaf that holds", step.variable.item())
```

Because the record is written while the program runs, an `if` or a loop needs no special care. Only what really ran is
on it.

::: trace
Under each result you see the name of its `grad_fn`. Work out `w.grad` before each of the two calls of `backward()`.

```python
import torch

x = torch.tensor([3.0, 1.0])
w = torch.tensor([1.0, 2.0], requires_grad=True)
pred = w * x
total = pred.sum()
error = total - 4
loss = error ** 2
loss.backward()  #? w.grad
penalty = 2 * w.sum()
penalty.backward()  #? w.grad
```

The first walk brings 2 * error = 2 back to every cell of `pred`, and from there 2 * x = [6, 2] to `w`. The second walk
brings [2, 2], and it is added. `w.grad` has the shape of `w`, as every gradient has the shape of its tensor.
:::

::: quiz
`w` was made with `requires_grad=True` and `x` without. After these lines, which tensors have a gradient in `.grad`?

```python
h = w * x
loss = (h ** 2).sum()
loss.backward()
```

- [ ] `w`, `h` and `loss`, because all three are on the record :: The walk does pass through all of them. But the gradients of results are thrown away on the way. What is special about the place where the walk ends?
- [ ] `w` and `x`, the two inputs :: Both are inputs. But only one of them was marked, and nothing is worked out for the other.
- [ ] Only `loss`, because `backward()` was called on it :: `loss` is where the walk starts. The results are stored where it ends.
- [x] Only `w` :: It is a leaf and it requires a gradient. `x` did not ask, and `h` and `loss` are results. If you need the one of `h`, call `h.retain_grad()` before `backward()`.
:::

## Gradients add up, for two reasons

**Within one walk: two paths.** In `loss = h * w` with `h = 2 * w`, the tensor `w` reaches the loss by two paths,
directly and through `h`. Moving `w` moves the loss along both, so the two contributions must be added. That is the
chain rule, not a choice.

**Between two walks: a choice.** `backward()` treats `.grad` as a running total. That is handy when a loss comes in
parts: call `backward()` for each part, and the total is the gradient of their sum. The price is that nobody clears the
total for you. See what happens if you forget:

::: trace
The loss is smallest at w = 2. Each round takes a step against the gradient, but `w.grad` is never cleared. Predict it
in every round. (The update stands inside `torch.no_grad()`; the reason comes further down.)

```python
import torch

w = torch.tensor(6.0, requires_grad=True)
for step in range(3):
    loss = (w - 2) ** 2
    loss.backward()  #? w.grad.item()
    with torch.no_grad():
        w -= 0.25 * w.grad
```

The slopes were 8, 4 and -2, but `w.grad` held 8, 12 and 10. In the last round the true slope said "go right", and `w`
still went left, from 1 to -1.5, because old slopes were part of the total.
:::

So a loop has to clear the gradient once per round, with `w.grad = None`. (An optimiser's `zero_grad()` does this for
all its tensors.) Any place works as long as it lies between the update and the next `backward()`.

If you want a gradient in a variable of your own, `torch.autograd.grad(loss, w)` returns it (in a tuple) and adds
nothing to any `.grad`.

## The record is used once

After `backward()` the kept values are freed, because they can take a lot of memory. A second `backward()` on the same
loss normally fails: "Trying to backward through the graph a second time". The usual cure is to compute the loss again,
which writes a new record. If you really need the same record twice, pass `retain_graph=True` to the first call.

## Two ways to stay out of the record

| | `with torch.no_grad():` | `h.detach()` |
|---|---|---|
| applies to | every operation inside the block | one tensor |
| what you get | results without a `grad_fn` | a second tensor without a `grad_fn`, with the same memory as `h` |
| what it leaves alone | the marks on tensors that exist already | `h` itself, which stays on the record |
| use it for | evaluation, updates | "in this place, treat `h` as a constant" |

Neither changes any value. They only change what `backward()` can see. A detached tensor shares its numbers with the
original, so an in-place change of one shows in the other.

::: predict
Two lines: the loss, then the gradient. Which paths from `w` to the loss are on the record?

```python
import torch

w = torch.tensor(3.0, requires_grad=True)
h = 2 * w
loss = h * w + h.detach() ** 2
loss.backward()
print(loss.item())
print(w.grad.item())
```

The value does not notice the `detach`: 6 * 3 + 6 ** 2 = 54.0. For the gradient, the second term is a constant. The
first one has two paths: `h` = 6 from moving `w` directly, and 2 * `w` = 6 through `h`. Together that is 12.0.
:::

## An update belongs outside the record

A step of gradient descent changes `w` itself. That is not a part of the loss, so it must not be recorded, and `w` must
still be the same leaf afterwards.

::: quiz
`w` is a leaf that requires a gradient, and `loss.backward()` has just run. The program will go on with more rounds of
"loss, `backward()`, step". Which step is right?

- [ ] `w -= 0.1 * w.grad` :: This changes a leaf in place while the record is being written. PyTorch refuses: "a leaf Variable that requires grad is being used in an in-place operation".
- [ ] `w = w - 0.1 * w.grad` :: This runs. But the subtraction is recorded, so the new `w` is a result and no longer a leaf. What will its `.grad` hold after the next round?
- [x] `with torch.no_grad(): w -= 0.1 * w.grad` :: Nothing is recorded, the numbers change in place, and `w` is still the same leaf.
- [ ] `with torch.no_grad(): w = w - 0.1 * w.grad` :: Nothing is recorded, that is right. But `w` is now the name of a new tensor, and a tensor made in this block does not require a gradient. The next `backward()` will fail.
:::

## Changing something that is still needed

An in-place operation (`y += 1`, `y[0] = 0`, `y.add_(1)`) overwrites numbers, and one of the steps back may have been
counting on them. Every tensor therefore counts its in-place changes. If a kept value has changed by the time
`backward()` wants it, you get an error and not a wrong gradient: "one of the variables needed for gradient computation
has been modified by an inplace operation". The cure is a new tensor: `y = y + 1`.

It depends on what the rule needs. The way back through `w ** 2` needs `w`. The way back through `w.exp()` needs the
**result**, because the slope of `exp` is `exp` again.

::: quiz
`w` is a leaf of shape (3,) that requires a gradient. Which of these programs fails in `backward()`?

- [ ] `y = w ** 2`, then `y += 1`, then `y.sum().backward()` :: The slope of `w ** 2` is `2 * w`. Was `w` changed?
- [x] `y = w.exp()`, then `y += 1`, then `y.sum().backward()` :: The slope of `exp` is its own result, so `y` was kept for the way back, and then it was changed.
- [ ] `y = 3 * w`, then `y += 1`, then `y.sum().backward()` :: The slope is 3, whatever stands in `y`. Nothing that is needed was overwritten.
- [ ] `y = w.exp()`, then `z = y + 1`, then `z.sum().backward()` :: `y + 1` makes a new tensor. The kept result of `exp` is untouched.
:::

Here are the three errors of this lesson together. Repair one function at a time and run the block again.

```python run
import torch

def same_record_twice(w):
    loss = w ** 2
    loss.backward()
    loss.backward()

def update_on_the_record(w):
    w -= 0.1

def overwrite_a_kept_value(w):
    y = w.exp()
    y += 1
    y.backward()

for f in (same_record_twice, update_on_the_record, overwrite_a_kept_value):
    try:
        f(torch.tensor(2.0, requires_grad=True))
        print(f.__name__, "-> fine")
    except RuntimeError as err:
        print(f.__name__, "->", str(err).split(". ")[0][:100])
```

## What it costs

- **Time.** The walk back takes a small multiple of the time of the way forward, however many leaves there are.
- **Memory.** Everything that was kept stays in memory until `backward()` has used it, or until nothing refers to the
  loss any more. When you only evaluate, `torch.no_grad()` keeps none of it.
- **A trap.** `total += loss` over many rounds ties every round's record to `total`. For a running sum or a list of
  losses, take the plain number: `loss.item()`.

## Your turn

::: arrange
The target is computed from `w` but counts as fixed. Print the gradient of the sum of squared errors.

```python
import torch
w = torch.tensor([1.0, 2.0], requires_grad=True)
with torch.no_grad():
    target = 3 * w
error = w - target
loss = (error ** 2).sum()
loss.backward()
print(w.grad.tolist())
```
:::

::: exercise lten05 complete
A drone hovers above a straight road, and a few posts measure how far away it is. Find its position with a few steps of
gradient descent. The loss is given; the three things that have to happen after it are missing.
:::

::: exercise lten06 write
Fit the two numbers of a decay curve, and return the history of the loss as plain numbers. No optimiser: the updates are
yours.
:::

::: explain
`backward()` adds to `.grad` and does not overwrite it. Why is adding necessary within one call, and why is it useful,
but also a trap, between two calls?
---
Within one call a tensor may reach the loss by several paths, and the gradient is the sum of what every path
contributes. Between calls it lets you handle a loss in parts: call `backward()` for each part and `.grad` holds the
gradient of the sum. It is a trap in a training loop, because old gradients stay in the total until you clear them, and
the steps then follow a mixture of old and new slopes.
:::

## How to recognise it

Four symptoms point to this lesson. A `.grad` is `None`: the tensor is not a leaf, did not ask, or lies behind a
`detach` or a `no_grad`. A loss falls and then climbs, although the step is small: look for the line that clears the
gradients. Memory grows from round to round: something holds on to old losses. And "modified by an inplace operation":
look for `+=` or an assignment to a slice.

When you only want predictions, none of this is needed: put the whole computation under `torch.no_grad()`.

In the gym, "Autograd Mechanics" (pt04) asks for five small tools that treat gradients as values: returned and not
stored, blocked, redirected, and taken twice. Before each one, ask which tensors are leaves and which paths are on the
record.
