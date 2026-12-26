+++
id = "att3"
title = "A block, and a stack of blocks"
minutes = 50
tier = "core"
requires = ["att2", "mod1", "mod5"]
leads_to = ["ar04", "ar05", "ar07"]
summary = "Say why a block adds and where it normalizes, follow token ids to a first loss, and count the parameters of any part."
+++

**After this lesson you can** say what the additions and normalizations of a transformer do to a signal and to its
gradient, follow token ids all the way to a loss, name the first loss to expect, and count the parameters of any part
on paper.

## Start with a guess

The same small part is applied three times. In one chain its output replaces the value, in the other it is added to it.
Guess first; a wrong answer is fine.

::: predict
What does this print? (Two numbers, written as floats.)

```python
def part(x):
    return 0.5 * x

replaced = added = 8.0
for _ in range(3):
    replaced = part(replaced)
    added = added + part(added)
print(replaced, added)
```

Replacing gives 8, 4, 2, 1. Adding keeps what was there and puts half of it on top: 8, 12, 18, 27. The first chain
loses its input a little more at every step. The second one always contains it.
:::

## Add to the input instead of replacing it

A transformer is a stack of many parts. If each part replaced its input, everything would have to squeeze through all of
them. So the output of a part is **added** to its input:

```text
replace    x --------- part ---------> new x

add        x ----+-------------(+)---> new x        new x = x + part(x)
                 |              ^
                 +---- part ----+
```

The straight line is called a **residual path** (also: skip connection). Three things follow:

- **One width.** A sum needs equal shapes, so every part returns the shape it was given, (batch, time, dim). That is why
  one number `dim` runs through the whole model.
- **The output is a sum.** Follow the straight line through the stack: the end is the start plus what part 1 added, plus
  what part 2 added, and so on. This running sum is called the **residual stream**. A part reads the stream and writes a
  contribution into it.
- **The gradient has a free path.** The slope of `x + part(x)` is 1 plus the slope of the part. However close to 0 the
  slope of the part is, the 1 stays.

::: trace
Two residual steps on a single number. The first part has the slope 3, the second one 0.5. Predict the gradient of the
start from the two slopes.

```python
import torch

x = torch.tensor(2.0, requires_grad=True)
a = 3 * x
h = x + a  #? h.item()
b = 0.5 * h
y = h + b  #? y.item()
y.backward()  #? x.grad.item()
paths = [1, 3, 0.5, 3 * 0.5]
total = sum(paths)
```

(1 + 3) * (1 + 0.5) = 6. Multiplied out, that is one term for each way through the two steps: past both parts, through
the first only, through the second only, through both. Without the straight lines only the last one, 1.5, would exist.
:::

## Where the normalization stands

Forty additions make the stream grow, and then every part gets inputs of another size. So a normalization joins in,
usually a layer norm: every position by itself, over its `dim` features. There are two places for it:

```text
after the addition  (post-norm)      new x = norm(x + part(x))
inside the branch   (pre-norm)       new x = x + part(norm(x))
```

Measure what each wiring does to a signal on its way through 40 small random parts, and to the gradient on its way back.
The last column compares the direction of the end with that of the start: 1 means the same, 0 means nothing is left of it.

```python run
import torch
import torch.nn.functional as F

def norm(x):
    return F.layer_norm(x, x.shape[-1:])                    # each position over its features

wirings = {
    "replace  ": lambda x, part: part(x),
    "add      ": lambda x, part: x + part(x),
    "post-norm": lambda x, part: norm(x + part(x)),
    "pre-norm ": lambda x, part: x + part(norm(x)),
}
for name, wire in wirings.items():
    torch.manual_seed(0)
    start = torch.randn(200, 64, requires_grad=True)        # (positions, features), size 1
    x = start
    for _ in range(40):
        weight = torch.randn(64, 64) / 16
        x = wire(x, lambda h: torch.tanh(h @ weight))       # (200, 64)
    (x * torch.randn(200, 64)).sum().backward()             # a gradient of size 1 enters at the end
    left = F.cosine_similarity(start, x, dim=1).mean()
    print(name, f"size {x.std():.0e}   gradient {start.grad.std():.0e}   start left {left:.2f}")
```

With "replace", signal and gradient are gone, near 1e-12. The three additions keep both at a usable size. The two places
of the norm differ in the last column:

- **Post-norm** holds the stream at size 1. But every normalization divides everything that was in the stream before, so
  early contributions fade from step to step.
- **Pre-norm** never touches the stream itself. The way from the first to the last block consists of additions only. The
  stream grows with depth, and each part still reads inputs of a fixed size.

This is a choice and not a law. The first transformer had the norm after the addition; deep stacks of that kind are
touchy at the start of training and need a step size that grows slowly. Most large language models today use pre-norm.
Its price: the stream leaves the last block without a fixed size, so **one more norm** stands behind the last block.

::: quiz
Someone wants pre-norm, `x + part(norm(x))`, and writes these two lines for every part of a deep stack:

```python
x = norm(x)
x = x + part(x)
```

What do they get?

- [ ] Pre-norm, as intended, because the part reads a normalized input :: The part does. Now look at the other term of the sum: which `x` is added there?
- [x] A stack in which the stream itself is normalized at every step :: The first line overwrites the stream, so the sum uses the normalized `x`. Over many steps this is the post-norm wiring, shifted by half a step.
- [ ] An error in `backward()`, because `x` was overwritten :: `x = norm(x)` gives the name to a new tensor. Nothing is changed in place, so the gradient passes.
- [ ] The same numbers as pre-norm, only computed in two lines :: Try one feature vector with large numbers and a part that returns 0. Pre-norm gives the vector back unchanged. And here?
:::

## Two kinds of part: exchange, then work alone

A **block** holds two parts, each with a residual path and a norm of its own.

- **Attention** is the only place where positions exchange anything (see the lesson "Attention is a soft lookup").
- The **feed-forward part** is a small network with one hidden layer. It is applied to every position by itself, with the
  same weights: (batch, time, dim) → (batch, time, hidden) → (batch, time, dim). A hidden width of 4 * dim is a habit,
  not a necessity.

So one part collects, and the other works on what was collected. In the program below, `so_far` stands in for attention:
every position takes the plain mean of itself and everything before it.

::: predict
Only position 1 of the input is changed. Which positions of the output change? Two lists of four True or False.

```python
import torch
from torch import nn

torch.manual_seed(0)
x = torch.randn(4, 3)          # (time, dim)
other = x.clone()
other[1] = 0.0
alone = nn.Sequential(nn.Linear(3, 5), nn.Tanh(), nn.Linear(5, 3))

def so_far(x):
    return torch.stack([x[: t + 1].mean(dim=0) for t in range(4)])

for part in (alone, so_far):
    print((part(x) != part(other)).any(dim=1).tolist())
```

The network treats each row by itself, so only row 1 changes. The mean of everything so far contains row 1 from position 1
on, so positions 1, 2 and 3 change. Position 0 sees nothing that comes later.
:::

**A gate.** Many models use a feed-forward part with two branches in place of one. Both read the same input through
weights of their own, and they are multiplied feature by feature: one branch says *what*, the other *how much of it
passes*. With a sigmoid as the gate, a number between 0 and 1:

| | feature 0 | feature 1 | feature 2 |
|---|---|---|---|
| value branch | 4 | -2 | 6 |
| gate branch, raw | 0 | 5 | -5 |
| gate = sigmoid(raw) | 0.50 | 0.99 | 0.01 |
| value * gate | 2.00 | -1.99 | 0.04 |

A ReLU can also switch a feature off, but only by the feature's own sign. Here a separate weighted sum decides. Other
functions than the sigmoid are in use, also some that leave the range from 0 to 1. The price is a third weight table: two
lead into the hidden layer and one leads back. To pay for it, the hidden width is usually cut to 2/3, since
3 * (2/3) = 2.

## From token ids to a loss

```text
token ids             (batch, time)           whole numbers below vocab
embedding             (batch, time, dim)      a trainable row per token, and a mark of its position
block, block, ...     (batch, time, dim)
last norm             (batch, time, dim)
projection            (batch, time, vocab)    a raw score for every token of the vocabulary
```

The scores at position t are about the token at position **t + 1**. So the targets need no labels: they are **the same
ids, shifted by one**. A text of 5 ids gives 4 training examples in a single pass. That is honest only because a causal
mask keeps every position from seeing later ones (see the lesson "Heads and masks").

::: hand show=text,scores,used labels=scores[read,vocab]
A model has read the first four words of `text`. Row t of `scores` belongs to position t (the word it has read there
stands at the left), and there is one column per word of the vocabulary. The loss of a position uses the score of the
word that comes **next** in `text`. Click that cell in every row, from the top row to the bottom row. You are finished
when every row has been used.

```python
import torch

vocab = ["the", "cat", "dog", "saw", "ran"]
text = ["the", "cat", "saw", "the", "dog"]
read = text[:-1]
scores = torch.tensor([[0, 3, 2, -1, 1], [1, 0, -2, 4, 5], [6, 2, 1, 0, -3], [-1, 4, 2, 0, 1]])
used = []
for t in range(4):
    target = vocab.index(text[t + 1])
    used.append(int(scores[t, target]))  #! pick scores[t, target]
```

The two rows that read "the" have different targets, because different words follow. In row 1 the model prefers "ran" to
the "saw" that really came, and in row 3 "cat" to "dog": these two positions have the highest losses.
:::

**The first loss is known in advance.** Before training, all scores should be close to each other. Then every token gets
the probability 1 / vocab, and the cross-entropy is **log(vocab)**: 6.9 for 1000 tokens, 10.8 for 50,000. A first loss far
above it means that the starting scores are too large, so the model is confident and wrong. (Random scores with a standard
deviation of 3 already give 11.2 for 1000 tokens.)

::: quiz
A language model with a vocabulary of 1000 tokens starts at a loss of 6.9. After a few hundred steps the loss is 0.01, also
on texts it has never seen. When it generates, it repeats the last token for ever. What is the most likely cause?

- [ ] The starting scores were too large :: Then the first loss would lie well above log(1000) = 6.9. This run started where it should.
- [ ] The training texts are too easy, so the model knows them by heart :: Learning by heart does not help on new texts, and the loss is low there too.
- [ ] The normalization behind the last block is missing :: That changes the size of the scores. It cannot tell the model which token comes next in a new text.
- [x] The targets are the input ids themselves, not shifted by one :: The model learned to name the token it is looking at. That works on every text and is useless for continuing one.
:::

A missing causal mask gives the same suspiciously low loss: the answer stands in the input, one place to the right.

## Counting, part by part

| part | trainable numbers |
|---|---|
| embedding | vocab * dim |
| linear map from n to m | n * m, and m more with a bias |
| layer norm | one scale and one shift per feature: 2 * dim |
| feed-forward part | two linear maps: dim to hidden, hidden to dim |
| attention | four linear maps from dim to dim: queries, keys, values, output; the number of heads does not matter |
| projection to scores | dim * vocab; if it uses the embedding's table, count that table once |

`time` and `batch` appear nowhere: the same numbers are used for every position. (A trainable table of positions is the
exception.)

::: predict
A plain feed-forward part and one with a gate, both without biases, for dim = 6. How many trainable numbers does each have?
Two lines.

```python
from torch import nn

plain = [nn.Linear(6, 12, bias=False), nn.Linear(12, 6, bias=False)]
gated = [nn.Linear(6, 8, bias=False), nn.Linear(6, 8, bias=False),
         nn.Linear(8, 6, bias=False)]
for part in (plain, gated):
    print(sum(layer.weight.numel() for layer in part))
```

Two tables of 6 * 12 and three tables of 6 * 8: 144 both times. The gated part has a table more, and its hidden width is 2/3
of 12, so the price is the same.
:::

## Your turn

::: arrange
A gated unit for one position: two branches from the same input, multiplied feature by feature.

```python
import torch
x = torch.tensor([1.0, -1.0])
to_value = torch.tensor([[2.0, 0.0, 5.0], [0.0, 4.0, 1.0]])
to_gate = torch.tensor([[1.0, 0.0, 3.0], [1.0, 0.0, 3.0]])
value = x @ to_value
gate = torch.sigmoid(x @ to_gate)
print((value * gate).tolist())
```
:::

::: exercise latt05 complete
Is the end of a text easier to predict than its beginning? One mean loss for every position. Line up scores and targets,
and mind the padding.
:::

::: exercise latt06 write
The final scores are made from a sum, so they can be taken apart: how much did the input and each part contribute?
:::

::: explain
With the norm inside the branch, `x + part(norm(x))`, a stack needs one more norm behind its last block. With the norm after
the addition it does not. Why?
---
With the norm inside the branch only the input of each part is normalized, never the stream itself. The stream is a sum of
many contributions, its size grows with the depth, and so would the size of the scores that the projection makes from it.
With the norm after the addition, the last step of every part, also of the last one, is a normalization.
:::

## How to recognize it

Three questions come up again and again. **Why the residual paths?** The output is the input plus contributions, and the
gradient has a path with slope 1. **Norm before or after, and what changes?** Say which of the two leaves the stream
alone, and what it needs at the end. **How many parameters, and which first loss?** Count by table, and say log(vocab)
before you run anything.

A residual path is not always possible: where the shape has to change, for example in the projection to the vocabulary,
there is nothing to add to.

In the gym, "Pre-LN Transformer Block" (ar04) asks for one block with its wiring, "Tiny GPT" (ar05) for the whole way from
ids to a loss together with its total count, and "RMSNorm and SwiGLU Feed-Forward" (ar07) for another norm and another
gate.
