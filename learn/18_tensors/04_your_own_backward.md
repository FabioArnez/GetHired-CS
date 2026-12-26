+++
id = "ten4"
title = "Write the backward pass yourself"
minutes = 50
tier = "deep"
requires = ["ten3"]
leads_to = ["pt05"]
summary = "Give autograd a backward rule of your own, get its shapes right, and test it, even when it is wrong on purpose."
+++

**After this lesson you can** replace the gradient that autograd would find by one of your own, return the right number
of gradients in the right shapes, and choose a test that fits, also when your gradient is wrong on purpose.

## Start with a guess

`torch.autograd.Function` lets you write both directions of an operation. `forward` computes the result. `backward`
receives in `grad` how the loss moves with that result. The one below has a mistake in its last line. Guess first; a
wrong answer is fine.

::: predict
What does this print?

```python
import torch

class Cube(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        return x ** 3

    @staticmethod
    def backward(ctx, grad):
        (x,) = ctx.saved_tensors
        return grad * 2 * x ** 2    # the true slope is 3 * x ** 2

x = torch.tensor(2.0, requires_grad=True)
loss = 10 * Cube.apply(x)
loss.backward()
print(x.grad.item())
```

The loss moves 10 times as fast as the cube, so `grad` is 10, and `backward` returns 10 * 2 * 4 = 80.0. The true
gradient is 120. Nobody complains: PyTorch does not compare your two functions. It uses what you return.
:::

So you write what stands on the record, and you are the one who tests it.

## Why anyone does this

Autograd finds a correct rule for nearly everything that is made of PyTorch operations. There are four reasons to write
your own all the same:

- **A better formula.** Autograd goes back through your steps one by one and never simplifies. On paper you may find a
  derivative that is shorter, or one that does not overflow.
- **Less memory.** Autograd keeps values for nearly every small step. A rule for the whole operation may need only one
  tensor, often the result.
- **A step that PyTorch cannot see.** Code in NumPy or C leaves no record. If you know its derivative, you can supply it.
- **A lie on purpose.** Rounding is flat almost everywhere, so its true slope is 0 and nothing in front of it can learn.
  Then people return a gradient that is false and useful.

## What arrives, and what you must return

Take an operation with two inputs and two outputs: `out = [x0 + x1, x0 * x1]`, at x0 = 2 and x1 = 5. Everything after it
has been handled already, so you are told how the loss moves with each output: `grad = [10, 3]`. Your question is: **how
much does the loss move if this input moves, given how much it moves with each output?** An input may reach the loss
through several outputs, and paths add up.

| | output 0 is x0 + x1 | output 1 is x0 * x1 | the loss moves by |
|---|---|---|---|
| given: loss per unit of the output | 10 | 3 | |
| x0 moves by 1 | output moves by 1 | output moves by x1 = 5 | 10 * 1 + 3 * 5 = 25 |
| x1 moves by 1 | output moves by 1 | output moves by x0 = 2 | 10 * 1 + 3 * 2 = 16 |

So `backward` receives `[10, 3]` and returns `[25, 16]`. It never sees the loss, and it does not need to.

The table of "how much does output i move when input j moves" is called the **Jacobian**. What you return is the
incoming vector multiplied by that table, so the job of `backward` has the name **vector-Jacobian product**.

::: hand show=J labels=J[outputs,inputs]
The operation takes the differences of neighbours: y0 = x1 - x0, y1 = x2 - x1, y2 = x3 - x2. `J` is its table: a row
for each output, a column for each input, and in each cell how much that output moves when that input moves by 1. All
cells show 0 at the start. Click every cell that is **not** 0, in reading order: upper rows first, and from left to
right within a row. You are finished when no such cell is left.

```python
import torch

outputs = ["y0", "y1", "y2"]
inputs = ["x0", "x1", "x2", "x3"]
J = torch.zeros(3, 4, dtype=torch.int64)
for i in range(3):
    J[i, i] = -1  #! pick J[i, i]
    J[i, i + 1] = 1  #! pick J[i, i + 1]
```

Each input stands in one column. The gradient for x1 uses column 1 and nothing else: `grad[0] * 1 + grad[1] * (-1)`.
Half of the table is 0, and for longer inputs nearly all of it. So a `backward` never builds the table. It computes the
product directly, here with one subtraction for each inner cell.
:::

In the most common case every output cell depends on one input cell, as in the cube. The table then has numbers on its
diagonal only, and the product is `grad * slope`, cell by cell.

You can also play the part of the loss yourself. `y.backward(v)` starts the walk at `y` with `v` as the incoming
gradient, in the shape of `y`.

::: predict
`y` holds running totals: `y[i]` is the sum of `x[0]` to `x[i]`. Which outputs does each input reach?

```python
import torch

x = torch.tensor([4.0, 5.0, 6.0], requires_grad=True)
y = x.cumsum(dim=0)
y.backward(torch.tensor([1.0, 10.0, 100.0]))
print(x.grad.tolist())
```

`x[0]` is part of all three totals: 1 + 10 + 100. `x[1]` is part of the last two, `x[2]` only of the last one. That
gives [111.0, 110.0, 100.0]. The way back through a running total is a running total from the other end.
:::

## The parts of a Function

Step through a correct cube. `backward` is called by PyTorch, in the middle of `loss.backward()`.

::: trace hide=ctx
Watch what `backward` receives in `grad`, and what becomes of the value it returns.

```python
import torch

class Cube(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        return x ** 3

    @staticmethod
    def backward(ctx, grad):
        (x,) = ctx.saved_tensors
        slope = 3 * x ** 2  #? slope
        return grad * slope  #? grad * slope

x = torch.tensor([1.0, 2.0], requires_grad=True)
y = Cube.apply(x)
loss = (5 * y).sum()
loss.backward()
```

`grad` was [5, 5] and has the shape of `y`. The result has the shape of `x` and was added into `x.grad`. The name
beside `y`, `CubeBackward`, comes from your own class: this is your step on the record.
:::

Five rules go with it:

1. **Call `Cube.apply(x)`**, never `Cube.forward`. Only `apply` puts the step on the record.
2. **`ctx` carries things from forward to backward.** Tensors that are inputs or outputs go through
   `ctx.save_for_backward(...)` and come back as the tuple `ctx.saved_tensors`. PyTorch then notices if somebody changes
   them in place. Plain numbers and flags are stored as attributes: `ctx.power = 3`.
3. **Return one entry for every input of `forward`**, in the same order, and `None` for whatever has no gradient, such as
   a Python number.
4. **Multiply by `grad`.** Without it the rule is right only when the loss is the plain sum of the outputs.
5. **Do not change `grad` in place.** Another step may be using the same tensor.

::: quiz
In a `torch.autograd.Function`, `forward(ctx, x, w, k)` returns `k * x * w`. Here `x` has shape (6, 4), `w` has shape
(4,), and `k` is a Python number. What must `backward(ctx, grad)` return?

- [ ] `k * grad * w` and `(k * grad * x).sum(dim=0)` :: Both formulas are right. But count the inputs of `forward`: PyTorch expects an entry for each of them.
- [ ] `k * w`, `(k * x).sum(dim=0)` and `None` :: These are the slopes of the operation alone. Where is the information about the rest of the way to the loss?
- [ ] `k * grad * w`, `(k * grad * x).sum(dim=1)` and `None` :: Check the second shape. A sum over axis 1 leaves (6,), and `w` has shape (4,).
- [x] `k * grad * w`, `(k * grad * x).sum(dim=0)` and `None` :: The first has the shape (6, 4) of `x`. Each number of `w` was used in 6 rows, so its 6 contributions are added, which leaves (4,). The number `k` gets `None`.
:::

## The shape rule, and a mistake that stays silent

A gradient has the shape of its input. If an input was stretched, sum over the axis it was stretched along; the lesson
"A gradient by hand, and how to check it" explains why.

PyTorch checks the shapes you return, but it is lenient. If the returned shape could have come from stretching the
input, PyTorch sums the extra axes itself, by the rule that shapes are aligned from the right. Otherwise it reports
"returned an invalid gradient". Take `x * s[:, None]`, one factor per row, with a `backward` that forgets the sum for
`s`. For `x` of shape (2, 3), the shape (2, 3) does not fit `s` of shape (2,), and you get the error. For `x` of shape
(3, 3) it does fit (3,), and PyTorch sums over the **rows**, which is the wrong axis. No error, wrong numbers.

So write the sum yourself, test with different lengths on every axis, and measure.

## Measure it: `gradcheck`

`torch.autograd.gradcheck(f, inputs)` moves every input number a little up and a little down, builds the table from the
differences, and compares it with the table that your `backward` gives. It returns `True` or raises an error that shows
both. Three conditions:

- **Inputs in `float64`** that require gradients. In `float32` the differences are so rough that correct rules fail.
- **Small inputs.** It costs about two runs of `forward` for every input number.
- **No corners nearby.** For `max(x, 0)` at 0 the measurement gives 0.5, halfway between the slopes of the two sides.

Here is the silent mistake. Run it, repair the last line of `backward`, and run it again.

```python run
import torch

class ScaleRows(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, s):                  # x (n, d), s (n,)
        ctx.save_for_backward(x, s)
        return x * s[:, None]                # (n, d)

    @staticmethod
    def backward(ctx, grad):                 # grad (n, d), like the output
        x, s = ctx.saved_tensors
        return grad * s[:, None], grad * x   # the second one should have shape (n,)

x = torch.arange(9, dtype=torch.float64).reshape(3, 3).requires_grad_()
s = torch.ones(3, dtype=torch.float64, requires_grad=True)
ScaleRows.apply(x, s).sum().backward()
print("s.grad   ", s.grad.tolist())
print("should be", x.sum(dim=1).tolist())
try:
    print("gradcheck:", torch.autograd.gradcheck(ScaleRows.apply, (x, s)))
except RuntimeError as err:
    print("gradcheck:", str(err).splitlines()[0])
```

## A better formula: `log(cosh(x))`

This function is used as a loss for errors: it looks like `x ** 2 / 2` near 0 and like `abs(x) - log(2)` far away.
Written directly it breaks for large errors, because `cosh(100)` is too large for a `float32`:

```python run
import math
import torch

class LogCosh(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        size = x.abs()
        return size + torch.log1p(torch.exp(-2 * size)) - math.log(2)    # the same function

    @staticmethod
    def backward(ctx, grad):
        (x,) = ctx.saved_tensors
        return grad * torch.tanh(x)

for name, f in (("direct ", lambda x: x.cosh().log()), ("by hand", LogCosh.apply)):
    x = torch.tensor([0.5, 50.0, 100.0], requires_grad=True)
    y = f(x)
    y.sum().backward()
    print(name, [round(v, 3) for v in y.tolist()], [round(v, 3) for v in x.grad.tolist()])
```

The direct version ends in `inf` and a gradient of `nan`: autograd goes back through `log` and then `cosh`, and
multiplies 0 by infinity. On paper the two steps combine to `tanh(x)`, which stays between -1 and 1. The memory shrinks
too: the direct version keeps `x` and `cosh(x)`, the other keeps `x`.

## When the gradient is a lie on purpose

`gradcheck` answers one question: does `backward` agree with the slope of `forward`? If you return something else on
purpose, it fails wherever the two differ, and that failure tells you nothing. Write your rule down in words first, then
test against those words: choose inputs, hand in a `v` of your choice with `y.backward(v)`, and compare `x.grad` with
what the rule says. Test the forward values separately.

::: quiz
The forward pass of an operation is a step: 0 below 0.5, and 1 from there on. Its `backward` passes `grad` on where `x`
is between 0 and 1, and returns 0 elsewhere. `gradcheck` reports a mismatch at x = 0.3. What do you conclude?

- [ ] `backward` has a bug, because `gradcheck` measures the truth :: It does measure the true slope of `forward`, which is 0 at 0.3. Was a slope of 0 what the author wanted?
- [ ] The step h of `gradcheck` is too large, a smaller one would pass :: A step function is flat around 0.3, however closely you look. The two sides disagree for another reason.
- [x] Nothing yet: the rule differs from the true slope by design, so it needs a test against its own description :: Hand in a `v` with `y.backward(v)` and check that it arrives unchanged between 0 and 1 and as 0 elsewhere.
- [ ] The inputs should be `float32`, like the model :: `float32` makes the measurement rougher. It cannot make a flat function steep.
:::

## Your turn

::: arrange
A backward rule is an ordinary function of `grad` and the kept tensors, so you can try it without a class. Print what
the rule for `a * b` returns when `b` was stretched over the rows of `a`.

```python
import torch
def product_rule(grad, a, b):
    return grad * b, (grad * a).sum(dim=0)
a = torch.tensor([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
b = torch.tensor([10.0, 1.0])
grad = torch.ones(3, 2)
g_a, g_b = product_rule(grad, a, b)
print(g_a.tolist(), g_b.tolist())
```
:::

::: exercise lten07 complete
The slope of a square root is infinite at 0, and one such zero can spread `nan` through a whole model. Write a root
whose value is exact and whose slope has a limit.
:::

::: exercise lten08 write
A clamp has slope 0 outside its range, so a parameter that has got outside stays there for ever. Write one that lets a
gradient through if it would bring the value back.
:::

::: explain
The `backward` of a `torch.autograd.Function` receives the gradient of the loss with respect to the output, and returns
the gradient with respect to the input. Why does PyTorch not ask for the full table of how every output moves with
every input?
---
The table has one cell for every pair of an output number and an input number. For a million of each that is 10¹² cells,
and in many operations nearly all of them are 0. The loss is a single number, so one incoming number for each output is
enough to work out one number for each input, and that can be done directly, at a cost close to that of the forward pass.
:::

## How to recognise it

Think of a custom backward when a gradient is `nan` or `inf` although the true slope is harmless, when an operation
keeps far more in memory than its rule needs, or when a step is flat (rounding, picking the largest) and something in
front of it has to learn. Otherwise leave the work to autograd. Often it is enough to write the forward pass in a more
stable way.

In an interview, name the shape of `grad` first (that of the output), then the shape of each returned gradient (that of
its input), then how you would test it. The gym exercise "Custom autograd.Function: Straight-Through Estimator and
Gradient Reversal" (pt05) asks for one honest gradient and several useful lies.
