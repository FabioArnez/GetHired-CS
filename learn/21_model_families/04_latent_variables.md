+++
id = "gen4"
title = "Models that invent: latent variables"
minutes = 50
tier = "core"
requires = ["vec5", "ten3", "mod5"]
leads_to = ["ar14"]
summary = "Say why a model draws its code at random, how a gradient passes through a draw, and what each of two loss terms does."
+++

**After this lesson you can** say why a model that should invent new pictures encodes each input as a distribution,
draw a random number so that a gradient passes through it, compute the divergence of two small tables of probabilities,
and explain what each term of the loss does alone.

## Start with a guess

An **autoencoder** is two networks in a row. The **encoder** squeezes an input into a short **code**, a few numbers. The
**decoder** rebuilds the input from the code. Both are trained together to make the rebuilt input match the original.
Guess first; a wrong answer is fine.

::: quiz
An autoencoder was trained on photos of faces. It squeezes each photo into 8 numbers and rebuilds it almost perfectly.
Now you draw 8 random numbers and run the decoder alone. What comes out?

- [ ] A new, sharp face, because the decoder has learned to draw faces :: It has learned to draw faces from the codes it was given. Were your 8 random numbers among them, or near one of them?
- [ ] The training face whose code is closest to the random numbers :: Nothing in a decoder looks up a stored code. It computes an output for any input, prepared for it or not.
- [x] Most likely something that is not a face :: The decoder was trained at the codes of real photos only, and nobody told the encoder where to put those. A random code usually lands where the decoder never had to be right.
- [ ] An error, because the code does not come from the encoder :: The decoder accepts any 8 numbers. The question is what it makes of them.
:::

## A code that nobody arranged

Eight little pictures of 12 pixels, a code of 2 numbers. After training, the rebuilt pictures are nearly perfect. Then the
decoder gets 1000 random codes:

```python run
import torch
import torch.nn as nn

torch.manual_seed(0)
items = (torch.rand(8, 12) < 0.5).float()                 # (pictures, pixels): black or white
encoder = nn.Sequential(nn.Linear(12, 32), nn.ReLU(), nn.Linear(32, 2))
decoder = nn.Sequential(nn.Linear(2, 32), nn.ReLU(), nn.Linear(32, 12), nn.Sigmoid())
opt = torch.optim.Adam([*encoder.parameters(), *decoder.parameters()], lr=0.01)
for step in range(600):
    opt.zero_grad()
    loss = ((decoder(encoder(items)) - items) ** 2).mean()
    loss.backward()
    opt.step()

def share_close(made):                                    # made: (n, 12)
    off = (made[:, None, :] - items[None, :, :]).abs().sum(dim=2)     # (n, 8): pixels that are off
    return (off.amin(dim=1) < 1).float().mean().item()

with torch.no_grad():
    print("the codes:", encoder(items).round().int().tolist())
    print("rebuilt from their codes:", share_close(decoder(encoder(items))))
    print("made from random codes:  ", share_close(decoder(torch.randn(1000, 2))))
```

The two shares say how many results are less than one pixel away from a real picture: all of the rebuilt ones, but only about
a quarter of the random ones. The codes lie scattered, some 10 away from the middle, with wide gaps. Rebuilding asks for
nothing else. Two things are missing: neighbours of a code should decode to something sensible, and the codes should lie
where we will later draw them.

## A cloud in place of a point

Let the encoder return a **distribution** for each input: which codes are likely, and how likely. The usual choice is one
bell curve (a **normal distribution**) for each number of the code, and a bell curve is described by two numbers:

- its **centre** (the mean): where the draws gather;
- its **width** (the standard deviation): about 2 of 3 draws land within one width of the centre, 19 of 20 within two. The
  square of the width is the **variance**.

For a code of 2 numbers the encoder returns 2 centres and 2 widths. The code that goes to the decoder is **drawn** from
them, anew every time the input comes by. So the decoder is trained on a whole cloud of codes around each centre. The place
where all clouds should gather is fixed in advance: the **standard distribution**, with centre 0 and width 1, from which
`torch.randn` draws.

| here | the usual name |
|---|---|
| the code | latent variable, z (latent: hidden, not in the data) |
| what the encoder returns for the input x | approximate posterior, q(z given x) |
| the standard distribution | prior, p(z) |
| an autoencoder of this kind | variational autoencoder, VAE |

## A draw blocks the gradient

The encoder has to learn from the rebuild error. So the gradient must travel back from the decoder through the code to the
centre and the width. The code was drawn at random. Does the way back exist?

::: predict
Both `a` and `b` are random numbers with centre 2 and width 3. Are they connected to `centre`? Two lines, `True` or `False`.

```python
import torch

centre = torch.tensor(2.0, requires_grad=True)
a = torch.distributions.Normal(centre, 3.0).sample()
b = centre + 3.0 * torch.randn(())
print(a.requires_grad)
print(b.requires_grad)
```

`sample()` hands you a finished number and no record of where it came from: False. `b` is computed from `centre` with a
plus sign, and autograd knows the way back through a plus: True. Both have the same distribution.
:::

A gradient answers "how much does the result move if I move the centre a little?" For a finished draw there is no answer,
because another draw would have had other luck. There is one as soon as the **luck is held fixed**: draw noise from the
standard distribution first, then compute the code from it.

```text
code = centre + width * noise                       centre   width   noise   code
                                                     2.0      3.0     0.5     3.5
move the centre by 0.1: the code moves by 0.1        2.1      3.0     0.5     3.6
move the width by 0.1:  the code moves by 0.05       2.0      3.1     0.5     3.55
```

The slope for the centre is 1, the slope for the width is the noise. The randomness comes in from the side, as an input that
needs no gradient. This is the **reparameterisation trick**.

::: trace
A code of two numbers, with the noise chosen by hand. Follow the gradient back to the centre and to the width.

```python
import torch

centre = torch.tensor([3.0, 1.0], requires_grad=True)
width = torch.tensor([0.5, 2.0], requires_grad=True)
noise = torch.tensor([2.0, -1.0])
code = centre + width * noise  #? code
wanted = torch.tensor([3.0, 0.0])
off = code - wanted
loss = (off ** 2).sum()
loss.backward()  #? width.grad
```

At the code the gradient is 2 * off = [2, -2]. It reaches `centre` unchanged and `width` multiplied by the noise: [4, 2].
Both are positive: in both cases a slightly smaller width would have brought the code closer to what was wanted.
:::

The same idea works for every distribution whose draws are a smooth formula of its parameters and some fixed noise, for
example with the ruler from the lesson "Random numbers you can reason about". It fails when the code is a choice among A, B
and C: a choice jumps and has no slope. Beware of `torch.normal(centre, width)`: its result looks connected, but the gradient
that arrives is 0.

## Two terms that pull against each other

The loss of such a model is a sum. The **rebuild term** is small when the decoder's output fits the input. The **code cost**
is small when the encoder's distributions are close to the standard one. Here is what each would do alone, for a code of one
number and the inputs a, b and c:

```text
rebuild term only     a|            b|                  c|      widths shrink to 0, gaps everywhere
code cost only                  (  a b c  )                     one cloud, the code says nothing
both                       (  a  )(  b  )(  c  )                side by side, around 0, few gaps
```

::: quiz
A variational autoencoder is trained with the rebuild term alone; the term that compares the codes with the standard
distribution is switched off. What happens to the distributions that the encoder returns?

- [ ] All centres move to 0 :: With the same centre for every input the decoder could not tell the inputs apart. Which term would reward that?
- [x] The widths shrink towards 0 :: Noise in the code only disturbs the rebuilding, and nothing charges for a narrow width. You get the plain autoencoder back, gaps included.
- [ ] The widths grow, so that the decoder sees more codes :: That would help you later, when you draw random codes. But training follows the loss, and the rebuild term gets worse with every bit of noise.
- [ ] They stay as they are, because the codes are drawn at random :: The draw is random, but its centre and width are outputs of the encoder and can be trained.
:::

## The extra cost of the wrong table

"Close to the standard distribution" needs a number. Start with two small tables of probabilities.

Say that an outcome of probability 1/2 costs 1, one of 1/4 costs 2, one of 1/8 costs 3: the cost is `-log2(probability)`, how
often you have to halve 1 to get there. Rare things are expensive. Now things happen as table `p` says, but your costs come
from another table `q`:

| outcome | p | q | cost by p | cost by q |
|---|---|---|---|---|
| A | 1/2 | 1/4 | 1 | 2 |
| B | 1/2 | 1/4 | 1 | 2 |
| C | 0 | 1/2 | never happens | 1 |
| average, weighted by p | | | **1** | **2** |

Using the wrong table costs 2 - 1 = 1 extra on average. This is the **Kullback-Leibler divergence** (KL) of p from q:

```text
KL(p || q)  =  sum_i  p_i * log(p_i / q_i)
            =  average cost by q  -  average cost by p,     both weighted by p
```

- **Never negative**, and 0 only if the tables are equal. No table describes what happens more cheaply than the true one.
- **Not symmetric.** Let things happen as `q` says: C occurs half of the time, and `p` gives it probability 0.
- **Infinite** in that case: something happens that the other table calls impossible. The reverse is harmless: C never
  happens under `p` and adds nothing to KL(p || q).

::: predict
Work it out with halvings. Two numbers.

```python
from math import log2

def extra_cost(p, q):
    return sum(a * log2(a / b) for a, b in zip(p, q))

p = [1/2, 1/4, 1/8, 1/8]
q = [1/4, 1/8, 1/2, 1/8]
print(extra_cost(p, q))
print(extra_cost(q, p))
```

For `p` against `q` the extra costs are 1, 1, -2 and 0, weighted 1/2, 1/4, 1/8, 1/8: that gives 0.5. The other way round
they are -1, -1, 2 and 0, weighted 1/4, 1/8, 1/2, 1/8: 0.625. A single outcome may get cheaper; the average never does.
:::

With the natural logarithm, which PyTorch uses, every cost is 0.69 times as large. Nothing else changes.

## The same number for bell curves

For two bell curves the sum becomes an integral, and it has an exact formula, so nobody has to estimate it by drawing. The
gym exercise on this model (ar14) asks you for it. Know first what it must say. The cost of one number of the code against
the standard distribution, with the natural logarithm:

| centre | 0 | 1 | 2 | 3 | 0 | 0 | 0 | 0 |
|---|---|---|---|---|---|---|---|---|
| width | 1 | 1 | 1 | 1 | 2 | 0.5 | 0.1 | 0.01 |
| code cost | 0 | 0.5 | 2 | 4.5 | 0.81 | 0.32 | 1.81 | 4.11 |

At centre 0 and width 1 it is 0. Moving the centre costs half of its square. For a narrow width the cost follows the
logarithm: every further factor of 10 adds 2.3, and a width of 0 would cost infinitely much. So no input can become a
point again.

**Why networks return the log of the variance.** The last layer can return any number, but a width must be positive. Read as
a logarithm, every output is allowed: 0 means variance 1, a negative number a narrow cloud, a positive one a wide cloud. The
code cost needs that logarithm anyway. To get the width you undo the log and take the root.

::: predict
A network returns three numbers, and each is read as the logarithm of a **variance**, here to base 2 to keep the numbers round.
Which three **widths** (standard deviations) are meant?

```python
import torch

log2_variance = torch.tensor([0.0, 4.0, -2.0])
width = (2.0 ** log2_variance) ** 0.5
print(width.tolist())
```

The variances are 1, 16 and 1/4, and the width is their root: [1.0, 4.0, 0.5]. Forgetting the root is a common bug. It raises
no error, because a wrong width is still a width.
:::

## Which cells are added, and which averaged

The two terms start with different shapes: one error per pixel, (batch, pixels), and one cost per number of the code,
(batch, numbers). Both are **added up over the example**, because the cost of independent parts is the sum of their costs.
Only then comes the average over the batch. Take 1000 pixels with an error of 0.05 each and 10 numbers with a cost of 2 each:

```text
sum over pixels,  sum over numbers        50    + 20       the terms are of similar size
mean over pixels, sum over numbers         0.05 + 20       the rebuild term has nearly vanished
```

You get the second line when a loss function with its default `reduction="mean"` meets a hand-written sum. If you want another
balance, put a visible weight in front of one term.

::: quiz
The loss of a variational autoencoder adds two terms: the errors of the 784 pixels, summed, and the divergence of the codes from
the standard distribution, summed over the 20 numbers of the code. It works well. Then someone replaces the sum over the pixels
by a mean and leaves the rest as it is. What changes?

- [ ] Only the scale of the loss; a larger learning rate makes up for it :: That would be true if both terms were divided by 784. Compare what happened to the one and to the other.
- [ ] Nothing, because a constant factor does not change where the minimum is :: A factor on the whole loss does not. This factor stands in front of one of two terms.
- [ ] The rebuilt pictures get sharper, because each pixel counts for itself :: Each pixel now counts 784 times less. Who gains when the errors count less?
- [x] The divergence now counts 784 times as much against the errors, and the codes may stop saying anything :: The model can lower its loss most by making every distribution the standard one, whatever the input is.
:::

## Making something new, and a code that is ignored

To **generate**, leave the encoder out. Draw a code from the standard distribution, one `torch.randn` per number, and run
the decoder once. This works because the code cost has kept the clouds where these draws land.

The model can fail in a quiet way. If the code cost is too strong, or the decoder can do well without the code, the encoder
returns centre 0 and width 1 for **every** input. The code cost is then close to 0, which looks like success, but the decoder
learns nothing about the input from it. This is **posterior collapse**. To find it, look at the cost of each number of the code:
one that stays near 0 is not used. A common remedy is to start with a small weight on the code cost and to raise it slowly.

::: note Why the loss is called a bound
The wish behind the loss is a model that gives real pictures a high probability. The exact probability of a picture is an
average over all possible codes, which is out of reach. The two terms together, averaged over the draws and with the sign
turned round, are never above the logarithm of that probability: they are the **evidence lower bound** (ELBO), and training
pushes it up. For this to hold, the errors must be negative logs of probabilities, such as binary cross-entropy for black and
white pixels.
:::

## Your turn

::: arrange
Draw from a stretch between two trainable ends, with the random numbers given. Print the gradient for each end.

```python
import torch
low = torch.tensor(2.0, requires_grad=True)
high = torch.tensor(6.0, requires_grad=True)
u = torch.tensor([0.25, 0.25, 0.5])
drawn = low + (high - low) * u
loss = drawn.sum()
loss.backward()
print(low.grad.item(), high.grad.item())
```
:::

::: exercise lgen07 complete
Draws between 0 and 1 whose distribution has one trainable parameter. There is no centre and no width here, so find the
formula that turns a uniform number into a draw.
:::

::: exercise lgen08 write
A code that consists of choices among a few options, with a table of probabilities for each. Which examples have an expensive
code, and which numbers of the code are not used at all?
:::

::: explain
The encoder of a variational autoencoder returns a centre and a width. Why can it not learn if the code is drawn from them with
`sample()`, and what changes when the code is computed as centre + width * noise, although the result has the same distribution?
---
A finished draw is a number without a record, and "how would it change if the centre moved?" has no answer when the luck may
change as well. With the noise drawn first, the code is an ordinary function of centre and width, with the slopes 1 and noise.
The randomness enters as an input that needs no gradient, so the error of the decoder reaches the encoder.
:::

## How to recognise it

"Generate new examples", "a smooth space of codes" and "how uncertain is the encoding?" point to a code with a distribution.
If you only want to compress, a plain autoencoder is enough.

An interviewer will ask three things. Why can you not send a gradient through a sample, and what do you do about it? What
happens to the codes if you drop one of the two terms? Over which axes do you add, and over which do you average?

In the gym, "Variational Autoencoder and the ELBO" (ar14) asks for the exact code cost of bell curves, the draw, the two
networks and the loss with its sums in the right places.
