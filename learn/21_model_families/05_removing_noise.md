+++
id = "gen5"
title = "Learning to remove noise"
minutes = 50
tier = "core"
requires = ["vec5", "arr3", "mod2"]
leads_to = ["ar15"]
summary = "Mix signal and noise by a schedule, turn a guess of the noise into a guess of the picture, and explain the walk back."
+++

**After this lesson you can** say how much of a picture is left at every step of a noise schedule, turn a guess of the
noise into a guess of the picture, and explain how a network that removes noise makes new pictures, and why it takes many
steps.

## Start with a guess

A pixel of value 2 is mixed with a random number, the noise, which happens to be -1. Guess first; a wrong answer is fine.

::: predict
What are the two lines?

```python
picture, noise = 2.0, -1.0
mixed = 0.6 * picture + 0.8 * noise
print(round(mixed, 2))
print(round((mixed - 0.8 * noise) / 0.6, 2))
```

The mixture is 1.2 - 0.8 = 0.4 and looks like neither of the two. But whoever knows the noise can take it out again and gets
the pixel back: 2.0. The two factors are fixed and known, so the noise is the only secret.
:::

So a network that can guess the noise in a picture can clean the picture. This lesson is about how it learns that, and how it
ends up inventing pictures. This kind of model is called a **diffusion model**.

## Destroying is easy

Making a picture from nothing is hard to learn. Destroying one is easy: add a little noise, again and again, until nothing
but noise is left. Every one of these steps can be produced for free, and each comes with the right answer to the question
"what was added?". So a network can learn to undo them.

```text
step 0         step 1         step 2         ...         last step
picture   ->   grainy    ->   blotchy   ->               pure noise       destroy: a fixed recipe
picture   <-   grainy    <-   blotchy   <-               pure noise       undo: learned
```

If the last step is pure noise, whatever the picture was, then you can start there with **fresh** noise and walk back. You
arrive at a picture that nobody destroyed: a new one.

## How much of the picture is left

A **schedule** says for every step t how much is left of the picture. The mixture at step t is

```text
mixed = (picture factor) * picture + (noise factor) * noise            noise: drawn with torch.randn
```

A schedule with round numbers:

| step t | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| picture factor | 1 | 0.96 | 0.8 | 0.6 | 0.28 | 0 |
| noise factor | 0 | 0.28 | 0.6 | 0.8 | 0.96 | 1 |
| share of the picture (first factor squared) | 1 | 0.92 | 0.64 | 0.36 | 0.08 | 0 |

In every column the **squares** of the two factors add up to 1. The reason lies in how random amounts add. Measure the size of
the numbers by their standard deviation, the typical distance from the mean. When two independent amounts are added, the
squares of their sizes add up, not the sizes. The noise has size 1, and the pictures are scaled to about size 1 beforehand. So
the mixture has the size `sqrt(0.6 ** 2 + 0.8 ** 2) = 1` at step 3, and the same at every other step. The network never meets
numbers that are suddenly ten times larger.

Real schedules have many more steps, 1000 in the classic one, and end with a share very close to 0. The numbers are a choice,
and several schedules are in use.

::: quiz
Pictures and noise both have mean 0 and standard deviation 1 and are independent of each other. Someone mixes them as
`0.5 * picture + 0.5 * noise`. What is the standard deviation of the mixture?

- [ ] 1, because the two factors add up to 1 :: That would hold if the two always moved in the same direction. They are independent, so they often cancel each other in part.
- [ ] 0.5, the average size of the two parts :: 0.5 is the size of each part alone. Adding a second, independent part makes the spread larger than that.
- [x] About 0.71 :: The squares add up: 0.25 + 0.25 = 0.5, and the root of 0.5 is about 0.71. To keep the size at 1, the squares of the factors must add up to 1.
- [ ] About 1.41 :: That is the size of `picture + noise` without any factors. Now shrink it.
:::

## Many small steps are one jump

The recipe goes step by step. Each step keeps a certain share of what is there and fills up with fresh noise. So the share of
the picture that is left is a **product**: keep 0.64, then 0.25 of that, and 0.16 is left. The noise of the steps piles up to
one amount of noise again, and it fills exactly the rest: 0.84.

::: trace mark=keep[t]
One pixel of value 5 goes through three steps. `keep[t]` is the share that step t keeps, so numbers are multiplied by its root.
`noise_share` is the squared size of the noise that has piled up. At the end, compare the three small steps with one jump.

```python
keep = [0.64, 0.25, 0.25]
left = 1.0
pixel_part = 5.0
noise_share = 0.0
for t in range(3):
    left = left * keep[t]  #? left
    pixel_part = pixel_part * keep[t] ** 0.5
    noise_share = noise_share * keep[t] + (1 - keep[t])
jump_part = 5.0 * left ** 0.5  #? jump_part
jump_noise = 1 - left
```

Both ways the pixel shrinks from 5 to 1 and the noise ends with the squared size 0.96. The total share `left` says everything,
and the way there does not matter.
:::

That is what makes training cheap. To get a picture at step 700, nobody runs 700 steps. The products of the shares are worked
out once, before training, and then every step is a single mixture.

::: predict
Every step keeps half of the share. After how many steps is less than one hundredth of the picture left?

```python
left, steps = 1.0, 0
while left >= 0.01:
    left = left * 0.5
    steps = steps + 1
print(steps)
```

1/64 is still above 0.01 and 1/128 is below: 7 steps. The share shrinks by a factor, not by an amount, so even gentle steps
end in noise.
:::

## What the network is asked

One training example is made like this:

1. Take a picture from the data and draw a **step** at random.
2. Draw **noise** of the same shape as the picture.
3. **Mix** the two with the factors of that step.
4. Give the mixture and the step to the network, and ask it for the noise.
5. Compare: the mean of the squared differences.

One pass through the network per example, in the training loop you know. No step before or after it is needed.

**Why the noise and not the picture?** By the opening example the two answers are worth the same: from one of them and the
mixture you can work out the other. Take the mixture 0.4 at step 3 (factors 0.6 and 0.8). The guess "the noise is -1" means "the
picture is (0.4 + 0.8) / 0.6 = 2", and the guess "the picture is 2" means "the noise is (0.4 - 1.2) / 0.8 = -1". So it is a
choice, but it changes which errors count. Late in the schedule the picture factor is tiny. Dividing by it turns a small error
in the noise into a large one in the picture. At step 5 above it would be a division by 0, which is why schedules for this
recipe stop a little earlier.

**One step number per example.** The pictures of one batch are at different steps, so each needs its own two factors.

::: hand show=t,factors,used mark=t[i] labels=factors[part,step]
A batch of three pictures is mixed with noise. `t` holds the step of each picture, and `factors` has one column for every step:
the factor of the picture in the upper row, that of the noise in the lower row. Take the pictures from left to right (the
marker `i` shows whose turn it is). For each, click its picture factor and then its noise factor in `factors`. `used` collects
what you clicked. You are finished after the third picture. A cell may be used more than once.

```python
import torch

part = ["pic", "noise"]
step = ["t=0", "t=1", "t=2", "t=3", "t=4"]
factors = torch.tensor([[1.0, 0.96, 0.8, 0.6, 0.28],
                        [0.0, 0.28, 0.6, 0.8, 0.96]])
t = [3, 1, 3]
used = []
for i in range(3):
    s = t[i]
    used.append(round(float(factors[0, s]), 2))  #! pick factors[0, s]
    used.append(round(float(factors[1, s]), 2))  #! pick factors[1, s]
```

The column comes from `t`, never from the place in the batch. Pictures 0 and 2 are at the same step and share their factors,
but each gets noise of its own.
:::

In code, `picture_factor[t]` picks one number per example, shape (batch,). The pictures have the shape (batch, channels, height,
width). Shapes are aligned from the right, so the factors have to become (batch, 1, 1, 1) before they can stretch over the
pictures.

::: quiz
`x` holds 32 colour pictures and has shape (32, 3, 32, 32). `factor` has shape (32,), one number for each picture. What does
`factor * x` do?

- [ ] It multiplies every picture by its own number :: That is what was wanted. Write (32,) under (32, 3, 32, 32), aligned from the right. Which axis does it meet?
- [ ] It raises an error, because the shapes have different numbers of axes :: Missing axes are filled in on the left. An error needs two lengths that do not match.
- [ ] It multiplies every colour channel by its own number :: The channels have length 3, and `factor` holds 32 numbers.
- [x] It multiplies every column of pixels by its own number, the same in all pictures :: The 32 meets the last axis, the width, and happens to fit. No error. `factor[:, None, None, None]` puts the numbers on the axis of the batch.
:::

**How the network hears the step.** The same grain needs another answer at step 1 than at step 4. So the step number goes in as a
second input: usually it is turned into a row of waves of different speeds, as in the lesson "Telling positions apart", and
this row is added to the features inside the network or used to scale and shift them. In the same way one can pass a class or
a text, to **steer** what is made. If that condition is left out in some of the training examples, the network learns both guesses,
with and without it, and the difference between them can be exaggerated for a stronger effect.

## One step back

Now generate. The start is pure noise, and the network guesses the noise in it. One step back from step t to t - 1:

1. **Take apart**: the guessed noise gives a guess of the clean picture.
2. **Mix again**, with the factors of step t - 1.

With numbers, from step 3 to step 2: the mixture is 0.4, the guessed noise -1, so the guessed picture is 2. Mixed for step 2, that
is `0.8 * 2 + 0.6 * (-1) = 1.0`. Then ask the network again.

**Why not stop after "take apart"?** In heavy noise many pictures could be hidden, and the guess with the smallest squared error
is the **average** of them. The average of many sharp pictures is a blur. A step part of the way commits to very little. After
it the mixture is slightly clearer, fewer pictures fit, and the next guess is sharper. You can watch this with "pictures" of a
single pixel, of which only two exist, -1 and 1. For these the best possible guess of the picture can be written down, so no
network is needed:

```python run
import torch

# (picture factor, noise factor) from step 5, pure noise, down to step 0
schedule = [(0.0, 1.0), (0.28, 0.96), (0.6, 0.8), (0.8, 0.6), (0.96, 0.28), (1.0, 0.0)]

def best_guess(x, p, n):
    """The average of -1 and 1, each weighted by how probable it is behind the mixture x."""
    return torch.tanh(p * x / n ** 2)

def short(x):
    return [round(v, 2) + 0.0 for v in x.tolist()]

x = torch.tensor([-1.6, -0.5, 0.3, 0.9])            # (examples,): the pure noise we start from
for (p, n), (p_next, n_next) in zip(schedule, schedule[1:]):
    picture = best_guess(x, p, n)
    noise = (x - p * picture) / n                   # take apart
    x = p_next * picture + n_next * noise           # mix again, one step earlier
    print("guess", short(picture), "  now", short(x))
```

The first guess is 0 for all four: the average of all pictures, and not a picture. Step by step the guesses move to -1 or 1,
and the noise at the start decides which of them it will be. Remove the four pairs in the middle of `schedule` and look at
the result.

::: quiz
A network predicts the noise as well as anything can, trained with squared error. You give it pure noise, take its guess and jump
to the clean picture in a single step. What do you get?

- [ ] A sharp picture, because the predictions could not be better :: The best guess under squared error is an average. An average of which pictures, when the input gives no clue?
- [x] Something close to the average of all training pictures :: Pure noise fits every picture equally well, so the best guess is their average, a blur. The small steps are what lets one picture win.
- [ ] The training picture that is most similar to the noise :: The network does not search its training data, and squared error does not reward a single candidate when many are equally likely.
- [ ] Noise again, because the network has never seen an input without a picture :: It has: the last steps of the schedule are practically pure noise, and they are part of the training.
:::

**A little fresh noise.** Many slightly cleaner pictures could have led to the present one, and the classic recipe draws one of
them at random: a part of the guessed noise is replaced by fresh noise. For step 2 with its noise factor 0.6 this could be
`0.8 * picture + 0.48 * guessed noise + 0.36 * fresh noise`. The squares still add up: 0.48² + 0.36² = 0.6². So the mixture is
exactly as noisy as the network expects at step 2, and a part of its earlier mistakes is overwritten. At the last step nothing
may be added, because no later step would remove it. Walking back without any fresh noise, as above, is a choice too: then the
start decides everything.

## Another way to mix

The squares are a convention, not a law. Many newer models use a straight line instead, with a time t between 0 and 1:

```text
mixed = (1 - t) * picture + t * noise                 picture 2, noise -1

t           1       0.75     0.5     0.25     0
mixed      -1      -0.25     0.5     1.25     2       every step of 0.25 changes it by 0.75
```

On this line the mixture moves at a constant speed, `noise - picture`, here -3. The network is asked for that **direction**, and
one step back follows it a short way against the arrow. The size of the numbers is not constant any more (0.71 in the middle),
which causes no trouble in practice. In exchange there is no division by a factor that may be 0. This is known as flow
matching.

## What it costs

- **Training**: one pass through the network per example, whatever the number of steps.
- **Generating**: one pass per step, one after the other, 1000 for the classic recipe. That is the great weakness of these
  models. "Take apart and mix again" also works when some steps are left out, so 20 to 50 passes are common.

## Your turn

::: arrange
This time the picture is known and the noise is wanted. Mix, solve for the noise, and print it.

```python
import torch
picture = torch.tensor([1.0, -2.0, 3.0])
noise = torch.tensor([0.5, 1.0, -1.0])
p, n = 0.6, 0.8
mixed = p * picture + n * noise
found = (mixed - p * picture) / n
print([round(v, 2) for v in found.tolist()])
```
:::

::: exercise lgen09 complete
The training loss for the straight line: one time per example, pictures with any number of axes, and one loss for each example.
:::

::: exercise lgen10 write
Walk back along the straight line, over any list of times, and keep every guess of the clean picture on the way.
:::

::: explain
When a diffusion model with the classic recipe generates a picture, it adds a little fresh noise after every step back except the
last. Why is noise added at all by a method that wants to remove it, and why not at the end?
---
A step back lands on a mixture that should still contain the noise of the step before. The network was trained on mixtures with
exactly that amount, and the guessed noise alone, scaled down, would leave too little. Fresh noise fills the gap, makes the result
one random possibility among many, and overwrites earlier mistakes. After the last step no pass follows, so noise added there
would stay in the picture as grain.
:::

## How to recognise it

"Generate from noise", "denoise" and "undo a known corruption" point here. The model of the lesson "Models that invent: latent
variables" generates in a single pass and tends to blur; this one is slower and sharper. When speed matters more than detail,
that is an argument against it.

An interviewer will ask three things. How do you train at step 700 without running 700 steps? Why does generating take many steps
when one guess of the noise already gives a picture? And why ask for the noise, and what would change if you asked for the
picture?

In the gym, "DDPM: Noise Schedule, Training Loss, Sampling Step" (ar15) asks for the classic recipe: its schedule, the mixture
for a batch with one step per example, the loss, and the step back with the right amount of fresh noise.
