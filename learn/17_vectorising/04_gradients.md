+++
id = "vec4"
title = "A gradient by hand, and how to check it"
minutes = 50
tier = "core"
requires = ["arr1", "arr2", "arr3"]
leads_to = ["np07", "np08", "np12", "np13", "np14"]
summary = "Derive the gradient of a small loss by going backwards through its steps, and measure whether it is right."
+++

**After this lesson you can** derive the gradient of a loss by going backwards through its steps, use shapes to catch
mistakes, and check the result by measuring.

You need no more calculus than the short table below. If yours is rusty, that is fine.

## Start with a guess

The program below moves a number a little up and a little down, and looks at how much a loss changes. Guess first; a
wrong answer is fine.

::: predict
What does this print? You can work it out from the formula, or with the two values 5.003 ** 2 = 25.030009 and
4.997 ** 2 = 24.970009.

```python
def loss(a):
    return (3 * a - 1) ** 2

h = 0.001
slope = (loss(2 + h) - loss(2 - h)) / (2 * h)
print(round(slope))
```

The loss changes by 0.06 while `a` moves by 0.002, so it changes 30 times as fast as `a` does. That number is the
derivative of the loss at a = 2. By formula: the derivative of `u ** 2` is `2 * u`, here 2 * 5 = 10, times 3 because u
moves three times as fast as `a`.
:::

## A derivative can be measured

A **loss** is one number that says how bad a result is. The **derivative** of the loss with respect to a number `a`
answers one question: if I move `a` a little, how much does the loss move, per unit of `a`? A derivative of 30 means
that moving `a` by 0.01 moves the loss by about 0.3. A negative derivative means that the loss goes down when `a` goes
up.

So a derivative is a fact about the program that you can measure, and that is how you will check your work. But a
measurement needs two runs of the loss for every single number, and models have millions of them. For the real
work you derive a formula. These local rules are enough for most losses:

| step | how fast the result moves when u moves |
|---|---|
| `c * u` | c |
| `u + c` | 1 |
| `u ** 2`, `u ** 4` | `2 * u`, `4 * u ** 3` |
| `sqrt(u)` | `1 / (2 * sqrt(u))` |
| `exp(u)`, `log(u)` | `exp(u)`, `1 / u` |
| a sum of many u | 1 for each of them |
| a mean of m values u | 1/m for each of them |

## Go backwards, and multiply

Write the loss as a chain of small steps and give every result a name. Then start at the loss and go back, one step at a
time. At each step, multiply what you have by the local rule of that step. This is the **chain rule**, used as
bookkeeping.

Here is `loss = (scale * x + shift - y) ** 4` for single numbers: x = 3, y = 3, scale = 2, shift = -1. Read the left
column down and the right column up.

```text
forward                          backward (dL/du means: how fast the loss moves when u moves)
u = scale * x  = 6               dL/dscale = dL/du * x     = 32 * 3      = 96
v = u + shift  = 5               dL/dshift = dL/dv * 1     = 32,   dL/du = dL/dv * 1 = 32
e = v - y      = 2               dL/dv     = dL/de * 1     = 32
L = e ** 4     = 16              dL/de     = 4 * e ** 3    = 32
```

Test it: with scale = 2.01, e is 2.03 and the loss is 16.98. It moved by 0.98 when scale moved by 0.01, which is close
to the 96 per unit that the formula promises. The rest of the difference is there because 0.01 is not very small.

**When a number is used twice, add.** In `L = a * b + a ** 2` the number `a` reaches the loss by two roads. Moving it
changes both terms, and the changes add up: b from the first road, `2 * a` from the second. With a = 3 and b = 2 that is
2 + 6 = 8.

So there are three rules: go backwards, multiply along a road, add where roads meet.

## With arrays: the shape rule

The loss stays one number, but now it depends on an array, say of shape (5, 3). Each of the 15 numbers has its own
derivative. Written in the same places, they form an array of shape (5, 3), which is called the **gradient** of the
loss with respect to that array. In general, **the gradient of a loss with respect to an array has the shape of that
array.** This is the shape rule.

It finds most mistakes before anything runs. Write the shape beside every gradient, and compare.

::: quiz
A loss is computed from a batch `x` of shape (32, 5) and weights `W` of shape (5, 3), by way of an output of shape
(32, 3). The loss is a single number. What is the shape of the gradient of the loss with respect to `W`?

- [ ] (32, 3), like the output :: That is the shape of the gradient with respect to the output. Every array has its own gradient.
- [ ] () because the loss is a single number :: The loss is one number, but it can be moved through any of the 15 numbers in `W`. Each needs its own answer.
- [ ] (32, 5, 3), one gradient for each example :: The loss is one number for the whole batch. What each example contributes has already been added up.
- [x] (5, 3), like `W` itself :: One derivative for each number in `W`, stored in the same place. That is what makes `W - step * gradient` possible.
:::

An operation on every cell, such as `e ** 4`, brings nothing new: each cell follows its own local rule, so
`4 * e ** 3` is worked out for the whole array at once. What is new is broadcasting.

## A stretched array was used many times

When `shift` of shape (4,) is added to a table of shape (3, 4), NumPy stretches it over the 3 rows. Nothing is copied,
but each number of `shift` is **used** three times. Which cells does one of them reach?

::: hand show=shift,pred
`shift` has shape (4,). It was added to every row of a table, which gave `pred` of shape (3, 4). Somebody now moves
`shift[2]` a little. Click the cells of `pred` that change, from the top row to the bottom row (rows and columns are
counted from 0), then press Done.

```python
import numpy as np

x = np.arange(12.0).reshape(3, 4)
shift = np.array([10.0, 20.0, 30.0, 40.0])
pred = x + shift
seen = 0
for r in range(3):
    seen += 1  #! pick pred[r, 2]
```

One number, three roads to the loss: one through each row. Where roads meet, you add. So the derivative for `shift[2]`
is the sum of the gradient of `pred` over column 2, and the gradient for all of `shift` is the sum over the rows.
:::

This gives the rule for broadcasting. **If an array was stretched along an axis on the way forward, sum its gradient
along that axis on the way back.** The shape rule reminds you: the gradient of `pred` has shape (3, 4), the one of
`shift` must have shape (4,), so axis 0 has to go.

A single number such as `scale`, multiplied into the whole table, was stretched over every cell. Its gradient is the
sum over all cells of "gradient of the result times what scale was multiplied by".

Now both together, for `loss = mean((scale * x + shift - y) ** 4)`, with 4 rows and 2 columns. There are 8 cells, so the
mean contributes a factor 1/8 to every cell (`e.size` is the number of cells).

::: trace
First the forward values, then the gradients in the opposite order. `g_e` stands for "the gradient of the loss with
respect to `e`". Say each shape before you look.

```python
import numpy as np

x = np.array([[1., 0.], [0., 2.], [2., 1.], [1., 3.]])
y = np.array([[2., -1.], [2., 2.], [5., 0.], [1., 6.]])
scale = 2.0
shift = np.array([1.0, -1.0])
e = scale * x + shift - y
loss = float((e ** 4).mean())
g_e = 4 * e ** 3 / e.size  #? g_e.shape
g_shift = g_e.sum(axis=0)  #? g_shift
parts = g_e * x
g_scale = float(parts.sum())  #? g_scale
```

`g_shift` has the shape of `shift`, and `g_scale` is a single number like `scale`. The cell with e = 2 dominates both: a
fourth power reacts strongly to the largest error. The factor 1/8 came in once, at the mean, and never again.
:::

::: predict
`shift` has shape (3,) and is added to a table of 4 rows. How fast does this loss move when `shift[1]` moves?

```python
import numpy as np

x = np.ones((4, 3))

def loss(shift):
    return float((2 * (x + shift)).sum())

up = np.array([0.0, 0.5, 0.0])
down = np.array([0.0, -0.5, 0.0])
print(round(loss(up) - loss(down)))   # shift[1] moved by 1 in all
```

`shift[1]` is added in each of the 4 rows, and each of those cells enters the loss with a factor 2: 4 * 2 = 8. If you
answered 2, you followed one road and there are four.
:::

::: quiz
Every row of a table `x` of shape (32, 5) gets its own correction: `out = x + c`, with `c` of shape (32, 1). You already
have `g`, the gradient of a mean loss with respect to `out`, of shape (32, 5). What is the gradient with respect to `c`?

- [ ] `g`, because the derivative of a sum is 1 :: The local factor is indeed 1. But compare the shapes: `g` has 160 numbers and `c` has 32.
- [ ] `g.sum(axis=0)` :: Along which axis was `c` stretched? It has one number per row, and that number was used in 5 columns.
- [x] `g.sum(axis=1, keepdims=True)` :: Each number of `c` was used in the 5 columns of its row, so those 5 gradients add up. `keepdims` gives the shape (32, 1).
- [ ] `g.mean(axis=1, keepdims=True)` :: The shape is right. But the mean in the loss has already put its factor into `g`; a second mean would divide again, by 5.
:::

## Check by measuring

A derived gradient can be wrong in ways that no error message reports. A model trained with it still learns, only
worse. So measure. Take one number, move it by a small step h in both directions, and see how the loss changes:

```text
slope = (loss(a + h) - loss(a - h)) / (2 * h)
```

**Why both directions?** Compare with the one-sided version `(loss(a + h) - loss(a)) / h`, for `a ** 3` at a = 2, where
the true derivative is 3 * 2 ** 2 = 12:

| h | one-sided | two-sided |
|---|---|---|
| 1 | 19 | 13 |
| 0.1 | 12.61 | 12.01 |
| 0.01 | 12.0601 | 12.0001 |

With a step ten times smaller, the one-sided error becomes ten times smaller and the two-sided error a hundred times. A
curve bends, and looking to one side only takes the bend for a part of the slope. Looking to both sides, the bend
cancels.

**How large a step?** Smaller is better, up to a point. This program prints how far both versions are from the true
derivative of `exp(a)` at a = 1:

```python run
import numpy as np

true = float(np.exp(1.0))
for k in range(1, 14):
    h = 10.0 ** -k
    one = (np.exp(1 + h) - np.exp(1)) / h
    two = (np.exp(1 + h) - np.exp(1 - h)) / (2 * h)
    print(f"h = 1e-{k:02d}   one-sided {abs(one - true):.0e}   two-sided {abs(two - true):.0e}")
```

The two-sided error shrinks until h is around 1e-5. From about 1e-8 on, both errors grow again. For a tiny h,
`loss(a + h)` and `loss(a - h)` agree in almost all of their digits, and their difference consists mostly of rounding.
The lesson "Numbers too large, too small, too close" explains this loss of digits. So use a step of about 1e-5 or 1e-6,
and `float64`. In `float32`, with only 7 digits, the measurement is too rough to tell a small mistake from rounding.

::: predict
The derivative of `a ** 2` at a = 1 is 2. What does this measurement give, rounded to a whole number?

```python
def loss(a):
    return a ** 2

h = 1e-20
slope = (loss(1 + h) - loss(1 - h)) / (2 * h)
print(round(slope))
```

A float64 has about 16 digits, so `1 + 1e-20` is stored as exactly 1, and so is `1 - 1e-20`. Both losses are 1 and their
difference is 0. A smaller step is not a more accurate one.
:::

**How to compare?** Look at the difference relative to the size of the numbers:

```text
relative error = |measured - derived| / (|measured| + |derived|)
```

A difference of 0.001 is fine for a gradient of 5000 and a disaster for a gradient of 0.002. In `float64`, a relative
error below 1e-6 is good, and one above 1e-3 almost always means a mistake. In between, try another step h, and ask
whether the loss has a corner nearby: at a corner, such as the one of `abs(u)` at 0, the slopes on the two sides differ,
and the measurement gives something in the middle.

This program checks one coordinate of `shift` for the loss of the trace. Run it, then introduce a mistake: leave out
`/ e.size`, or replace the sum by a mean.

```python run
import numpy as np

rng = np.random.default_rng(0)
x, y = rng.normal(size=(4, 2)), rng.normal(size=(4, 2))
scale, shift = 2.0, np.array([1.0, -1.0])

def loss(shift):
    return ((scale * x + shift - y) ** 4).mean()

e = scale * x + shift - y              # (4, 2)
g_e = 4 * e ** 3 / e.size              # (4, 2)
derived = g_e.sum(axis=0)[1]           # the gradient for shift[1]

step = np.array([0.0, 1e-5])           # moves shift[1] and nothing else
measured = (loss(shift + step) - loss(shift - step)) / 2e-5
print("derived ", derived)
print("measured", measured)
print("relative error", abs(measured - derived) / (abs(measured) + abs(derived)))
print("derived / measured", derived / measured)
```

The last line is worth printing when the check fails, because the ratio often names the mistake.

::: quiz
A loss is the mean over a batch of 8 examples. In a gradient check, the derived value is 8 times the measured one, at
every coordinate you try. What is the most likely mistake?

- [ ] The step h is too large :: A large step gives errors that differ from one coordinate to the next. It does not give the same whole number everywhere.
- [x] The derivation forgot that the loss is a mean :: The mean contributes a factor 1/8 to each example. Without it every derived value is 8 times too large. A ratio of -1 would point to a lost sign, a ratio of 2 or 1/2 to a square.
- [ ] A sum over the batch is missing :: Then the derived gradient would hold one term out of 8 and its ratio to the measured one would vary, and usually its shape would be wrong too.
- [ ] The loss was computed in float32 :: Rounding gives irregular errors, not an exact factor of 8.
:::

## What it costs

Going backwards takes about as long as going forward, give or take a small constant factor, however many numbers there
are. For the loss above both are O(n * d). Measuring costs two runs of the loss **for each number**. With a million
parameters that is two million runs. So the derived gradient does the work, and a measurement of a few coordinates, on a
tiny input, shows that it can be trusted.

The price of going backwards is memory: the backward lines need the forward values (`e` and `x` above), so those have to
be kept.

## Your turn

::: arrange
The loss is the sum of `e ** 3`, where `e = x + shift`. Print the gradient of the loss with respect to `shift`.

```python
import numpy as np
x = np.array([[1.0, 2.0, 0.0], [3.0, -1.0, 1.0]])
shift = np.array([0.0, 1.0, 2.0])
e = x + shift
g_e = 3 * e ** 2
g_shift = g_e.sum(axis=0)
print(g_shift.tolist())
```
:::

::: exercise lvec07 complete
A centre is pulled towards weighted points. The forward pass is given. Write the two backward steps, and say the shape
of each before you write it.
:::

::: exercise lvec08 write
One gain per sensor and one offset per channel: two arrays that are stretched in two different directions. Derive both
gradients on paper first. In the editor you can measure one coordinate of each to check yourself before you run the
tests.
:::

::: explain
A vector of shape (d,) was added to every row of a table of shape (n, d), and the loss is a mean over all cells. Why is
the gradient for the vector a sum over the n rows of the table's gradient, and not a mean?
---
Each number of the vector was used once in every row, so moving it changes n cells, and the changes of the loss that go
through these cells add up. The mean of the loss is a separate step: its factor 1 / (n * d) is already contained in the
gradient of every cell. Taking a mean over the rows would divide by n a second time.
:::

## How to recognise it

You need this whenever someone asks for a "backward pass", for a gradient "without autograd", or for a new loss whose
gradient you write yourself. Work in this order: name the forward steps, write the shape beside each, go backwards one
line per step, sum over every axis that was stretched, and measure one or two coordinates. In an interview, say the
shapes and the check aloud.

Not every problem needs a gradient. If the best value can be written down directly, take the formula: the point with the
smallest sum of squared distances to some points is their mean.

Matrix products follow the same rules: every weight is used once for each row of the batch, so its gradient is a sum
over the batch, and the shape rule tells you which way round the product goes. You are ready to derive these yourself:
np07 (linear regression), np08 (logistic regression), np12 (a two-layer network), np13 (a gradient check for arrays of
any shape) and np14 (batch norm, where every input reaches the loss by three roads).
