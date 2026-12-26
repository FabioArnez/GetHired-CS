+++
id = "gen3"
title = "Change a big model a little"
minutes = 50
tier = "deep"
requires = ["mod1", "mod4", "mod5"]
leads_to = ["ar13", "ar16"]
summary = "Add a trainable part to a model that already works, so that it changes nothing at first and can still learn."
+++

**After this lesson you can** correct a large frozen table with a few trainable numbers, add a new part to a trained model
so that nothing changes at the start, explain why that part learns all the same, and say which memory you save.

## Start with a guess

`@` is the matrix product: cell `[i, j]` of the result is row i of the left table times column j of the right one, added
up. Guess first; a wrong answer is fine.

::: predict
A shape and a row, on one line. What does this print?

```python
import torch

tall = torch.tensor([[1], [2], [0]])    # (3, 1)
wide = torch.tensor([[1, 0, 3, 2]])     # (1, 4)
change = tall @ wide
print(tuple(change.shape), change[1].tolist())
```

The result has a row for each row of `tall` and a column for each column of `wide`: (3, 4). Every one of its rows is the
row in `wide` times one number, and for row 1 that number is 2. So 3 + 4 = 7 numbers describe a table of 12.
:::

## A big table from two small ones

With one column in `tall`, all rows of the product are multiples of a single row. With two columns, every row is a mixture
of two rows:

```text
tall (3, 2)     wide (2, 4)          tall @ wide (3, 4)

  1  0           1  0  3  2           1  0  3  2       1 * first + 0 * second
  2  1     @     0  1  1  0     =     2  1  7  4       2 * first + 1 * second
  0  3                                0  3  3  0       0 * first + 3 * second
```

The smallest number of rows from which a table can be mixed in this way is its **rank**. The product of shapes (n, r) and
(r, m) has rank r at most, and it takes `r * (n + m)` numbers in place of `n * m`. For a table of 4000 by 1000:

| r | numbers in the two factors | share of the 4,000,000 |
|---|---|---|
| 1 | 5,000 | 0.1 % |
| 8 | 40,000 | 1 % |
| 800 | 4,000,000 | 100 %: nothing is saved |

**Low rank** means that r is much smaller than n and m. The price is that not every table can be written like this: a table
of unrelated numbers has the rank of its shorter side, here 1000.

## Correct a table that already works

A trained model should learn a new task, close to the old one. Training its large weight tables again costs memory for every
single number. The alternative: **freeze** the table, that is, never change it, and train a correction of low rank beside it.

```text
new table  =  frozen table  +  tall @ wide          (n, m) = (n, m) + (n, r) @ (r, m)
```

This is the idea behind **LoRA**, low-rank adaptation. It rests on an assumption, not on a law: the table may be
complicated, but the *change* that the new task needs is simple. For a task near the old one that is often true.

The old model works, so the correction must not damage it before it has learned anything. At the start `tall @ wide` has to
be 0, which a factor full of zeros achieves. But which one, or both? Look at the smallest case, in which each factor is one
number:

```text
new = 5 + b * a          g = gradient of the loss for `new`

if b moves a little, new moves a times as much:     gradient of b = a * g
if a moves a little, new moves b times as much:     gradient of a = b * g
```

**Each factor receives its gradient through the other one.** So the start decides who can learn:

| start | b * a | gradient of b | gradient of a | what happens |
|---|---|---|---|---|
| b = 2, a = 3 | 6 | 3 g | 2 g | both learn, but the output is wrong from the first moment |
| b = 0, a = 3 | 0 | 3 g | 0 | the old output; b moves at the first step, and a from the second on |
| b = 0, a = 0 | 0 | 0 | 0 | the old output for ever: nothing can move |

So exactly **one factor starts at zero, the other at random values**. That is a necessity. Which of the two gets the zeros
is often a free choice.

For tables the rule is the same. Let `G`, of shape (n, m), hold the gradient of every cell of the new table. Then the
gradient of `tall` is `G @ wide.T`, shape (n, r), and that of `wide` is `tall.T @ G`, shape (r, m).

::: trace hide=step,loss
Two steps with a learning rate of 1. The loss is made up so that the gradient of every cell of `change` is the number in `G`.
Watch when `wide` gets its first gradient.

```python
import torch

G = torch.tensor([[1., 0., 2.], [0., -2., 1.]])
tall = torch.zeros(2, 1, requires_grad=True)
wide = torch.tensor([[1., 1., 0.]], requires_grad=True)
for step in range(2):
    tall.grad = wide.grad = None
    change = tall @ wide
    loss = (G * change).sum()
    loss.backward()  #? wide.grad[0]
    with torch.no_grad():
        tall -= tall.grad  #? tall[:, 0]
        wide -= wide.grad
```

In the first round `tall` was 0, so `wide` received zeros and stayed where it was, while `tall` moved. In the second round
`tall` held -1 and 2, and the gradient of `wide` was -1 times the first row of `G` plus 2 times the second.
:::

## The same trick in front of a new branch

Often a whole **branch** is added, a few layers whose result is added to what was there before. One trainable number, a
**gate**, decides how much of it passes:

```text
y = x + gate * branch(x)          gate starts at 0, so y = x
```

A part whose output equals its input is called the **identity**. The model does not notice the new branch at first. Can it
learn?

::: predict
The branch multiplies `x` by `weight`. What are the three lines? All numbers are floats, so write 1.0 and not 1.

```python
import torch

x = torch.tensor([1.0, 2.0])
weight = torch.tensor([3.0, 1.0], requires_grad=True)
gate = torch.tensor(0.0, requires_grad=True)
y = x + gate * (weight * x)
y.sum().backward()
print(y.tolist())
print(gate.grad.item())
print(weight.grad.tolist())
```

The output is `x`, [1.0, 2.0]. If the gate opens a little, the sum grows by what the branch has to offer, 3 * 1 + 1 * 2 =
5.0. The weights stand behind a gate of 0, so nothing they do can be seen: [0.0, 0.0]. After the first step the gate is no
longer 0, and from then on the weights learn too.
:::

The gate and the branch are two factors again, and one of them is 0. You can also do without a
gate and start the last table of the branch at zero. Models that are trained from nothing use this too: a stack of a hundred
such blocks begins as the identity, so signals and gradients pass through it undamaged.

::: quiz
A trained network gets a new branch: `y = x + gate * (h @ last)`, where `h` is what the first layers of the branch make of
`x`. To be on the safe side, somebody starts `gate` **and** the table `last` at zero. What happens in training?

- [ ] The gate opens first, and then `last` begins to learn :: That is the order when the branch has something to offer. The gradient of the gate contains `h @ last`. What is its value?
- [x] Nothing in the branch ever changes :: The gradient of the gate contains `last`, which is 0, and that of `last` contains the gate, which is 0. The layers before them stand behind both.
- [ ] `last` learns first, and then the gate opens :: That is the order when the gate lets something through. The gradient of `last` contains the gate as a factor. What is its value?
- [ ] The branch learns as usual, after a slower start :: That is true when one of the two is zero. Write down the gradient of each and look for a factor that is not 0.
:::

::: note But equal starting values are a trap?
Units with equal weights stay equal for ever if they also receive equal gradients. Here the gradient of the zero-started
factor contains the random values of the other one, so its cells differ after the first step.
:::

## Two tables become one again

`frozen + tall @ wide` has the shape of the frozen table. So after training you can compute the sum once and store it in place
of the old table: this is called **merging**. The merged model is as large and as fast as the old one. Unmerged, each input
vector costs `r * (n + m)` multiplications more, provided that it meets the two factors one after the other. Build
`tall @ wide` first, and you pay for a full table each time.

There are reasons not to merge. One frozen model can serve many tasks, each with a small correction of its own. And if you
subtract the correction again, you get the old table back only up to rounding.

## A second input that turns the dials

A network sees an image and should also obey a **condition**: an action, a class, the time step of a process. How does a short
vector `c` steer a large network? You could glue `c` to the input. A common alternative lets it turn two dials per feature:

1. **Normalize** the features `h` of a layer, *without* a learned scale and shift: those would be the same for every input.
2. **Compute** a scale and a shift per feature from `c`, by a linear layer.
3. **Apply** them: `y = h * (1 + scale) + shift`.

Each example has its own `c`, so it has its own dials: `scale` and `shift` have shape (batch, features). All time steps of `h`,
shape (batch, time, features), share them.

The linear layer starts at zero, weights and bias. Then scale and shift are 0 for every `c`, and `y = h`. It learns from the
first step on, because its gradient is made of `h`, `c` and what comes back from the loss, and none of these starts at zero.

::: hand show=scale,shift,A,B,now labels=scale[example,feature] labels=shift[example,feature] labels=A[time,feature] labels=B[time,feature]
A batch of two examples, `A` and `B`, each with a row per time step and a column per feature. Row A of `scale` and of `shift`
belongs to example `A`, row B to example `B`. The layer replaces every cell h by h * (1 + scale) + shift, with the scale and
the shift of its example and its feature. Click every cell whose value **changes**, in reading order: `A` before `B`, upper
rows first, from left to right. The new value appears when you click. You are finished when no such cell is left.

```python
import torch

example, time = ["A", "B"], ["t0", "t1", "t2"]
feature = ["f0", "f1", "f2", "f3"]
scale = torch.tensor([[0, 1, 0, 0], [-1, 0, 0, 0]])
shift = torch.tensor([[0, 0, 0, 0], [0, 0, 0, 5]])
A = torch.tensor([[1, 2, -1, 0], [3, 0, 1, -2], [0, -1, 2, 1]])
B = torch.tensor([[2, 1, 0, -1], [0, 3, -2, 0], [1, -1, 1, 2]])
now = "A"
for t in range(3):
    for f in range(4):
        new = A[t, f] * (1 + scale[0, f]) + shift[0, f]
        if new != A[t, f]:
            A[t, f] = new  #! pick A[t, f]
now = "B"
for t in range(3):
    for f in range(4):
        new = B[t, f] * (1 + scale[1, f]) + shift[1, f]
        if new != B[t, f]:
            B[t, f] = new  #! pick B[t, f]
```

A scale of 1 doubles feature 1 of `A`, and a scale of -1 switches feature 0 of `B` off. A 0 stays 0 under any scale; a shift
moves it like every other cell. No dial knows about time steps: a column is treated in one way from top to bottom.
:::

::: quiz
A layer computes `y = norm(x) * scale + shift`. Both `scale` and `shift` come from a condition `c`, through tables that start at
zero. What is wrong with this start?

- [ ] Nothing: a table of zeros means that `c` has no influence yet :: `c` has no influence, that is right. Now put scale = 0 and shift = 0 into the formula. What is left of `x`?
- [ ] The tables can never learn, because they start at zero :: The gradient of the scale is made of `norm(x)`, `c` and the gradient of `y`. Is one of them 0?
- [x] The output is 0 for every `x` :: The features are multiplied by 0, and the layers before get no gradient. With `1 + scale` a zero means "leave it as it is".
- [ ] The output depends on `c` too strongly before anything is learned :: With tables of zeros, every `c` gives the same scale and the same shift. What do they do to `x`?
:::

## What is frozen, and what that saves

`layer.requires_grad_(False)` freezes all parameters of a layer. Autograd then computes no gradient for them, but gradients
still pass *through* the layer to what stands before it; running it under `torch.no_grad()` would cut that path. The optimizer
is given the new parameters only: `Adam([tall, wide])`. Take a model of 1 billion parameters in `float32`, 4 bytes each, and
corrections with 10 million:

| in memory | all trained | corrections only |
|---|---|---|
| parameters | 4 GB | 4.04 GB: the frozen ones are still used |
| gradients | 4 GB | 0.04 GB |
| Adam's two averages | 8 GB | 0.08 GB |
| layer outputs kept for the way back | depends on the batch | about the same |

The last row surprises people. The correction of an early layer gets its gradient through all the frozen layers after it, so
what they need for the way back is still kept.

::: quiz
A model with 2 billion parameters is trained with Adam. Now all of them are frozen, and small corrections in every layer, 10
million numbers in total, are trained. The batch stays the same. Which part of the memory hardly shrinks?

- [ ] The gradients of the parameters :: A frozen parameter needs no gradient, so there are 10 million of them in place of 2 billion.
- [ ] The running averages of the optimizer :: Adam keeps two numbers for each parameter it trains, and it trains 10 million now.
- [ ] None, everything shrinks to about half a percent :: That is the share of the trained parameters. Is there something in memory whose size depends on the examples in the batch?
- [x] The layer outputs that the backward pass needs :: The gradient still travels through every frozen layer on its way to the corrections before it.
:::

## Three checks

Whenever you add a part to a trained model, test three things: **the same output at the start**, exactly; **frozen parameters
unchanged** after some steps; **merged and unmerged agree** up to rounding. The model below scores pairs:
`u` describes a reader, `v` a book, and the score is `u @ table @ v`.

```python run
import torch

torch.manual_seed(0)
table = torch.randn(40, 30)                                 # the old model, frozen
wanted = table + torch.randn(40, 2) @ torch.randn(2, 30)    # what the new task needs
u, v = torch.randn(500, 40), torch.randn(500, 30)           # 500 pairs (reader, book)
tall = torch.zeros(40, 2, requires_grad=True)
wide = torch.randn(2, 30, requires_grad=True)

def score(t):
    return ((u @ t) * v).sum(dim=1)                         # (500,)

def corrected():
    return score(table) + ((u @ tall) * (v @ wide.T)).sum(dim=1)

target, copy = score(wanted), table.clone()
print("same at the start:", torch.equal(corrected(), score(table)))
opt = torch.optim.Adam([tall, wide], lr=0.05)
for step in range(301):
    opt.zero_grad()
    loss = ((corrected() - target) ** 2).mean()
    loss.backward()
    opt.step()
    if step % 100 == 0:
        print(f"step {step}: loss {loss.item():.4f}")
print("table unchanged:  ", torch.equal(table, copy))
merged = table + tall @ wide
print("merged - unmerged:", (score(merged) - corrected()).abs().max().item())
```

Start `tall` with `torch.randn(40, 2, requires_grad=True)`, and the first check fails. Start both factors at zero, and the loss
never moves. Then set the rank to 1 (in the shapes of `tall` and `wide`): the loss stops far above 0, because the wanted
change has rank 2.

## Your turn

::: arrange
A trained model gets a new last layer. Freeze what is there, add the layer, and print how many numbers will be trained.

```python
from torch import nn
model = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 2))
model.requires_grad_(False)
model.append(nn.Linear(2, 5))
trained = [p for p in model.parameters() if p.requires_grad]
print(sum(p.numel() for p in trained))
```
:::

::: exercise lgen05 complete
A frozen table of word vectors with a correction of low rank. This time it matters which factor starts at zero.
:::

::: exercise lgen06 write
A trained convolution gets a second input. Some demands hold only at the start and others for ever: read them twice.
:::

::: explain
A trainable correction `tall @ wide` is added to a frozen table of a trained model. Why does exactly one of the two factors start
at zero, and not neither or both?
---
With neither at zero, the correction is random at the start and damages a model that works. With both at zero, neither can
learn, because the gradient of each factor is a product that contains the other one. With one at zero, the output is that of
the old model, and the zero factor still gets a gradient through the random one. It moves at the first step, and from the
second step on the other one learns too.
:::

## How to recognize it

The signals: "adapt this model, but we cannot afford to train all of it", "one model for many customers", "the network should
also know the time step". Then ask: does the new part change nothing at the start, and can its zeros still learn? It is the
wrong tool when the new task is far from the old one, or when the model is so small that you can train all of it.

What interviewers ask, and you can now answer: Why is one factor zero and not both? Which memory does it save, and which not?
When would you merge, and when not?

In the gym, "LoRA Linear Layer" (ar13) puts a correction of low rank around the linear layers of any model, and "AdaLN-Zero
Conditioning" (ar16) steers a transformer block by scales, shifts and gates.
