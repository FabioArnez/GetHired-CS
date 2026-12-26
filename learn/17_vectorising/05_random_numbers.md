+++
id = "vec5"
title = "Random numbers you can reason about"
minutes = 50
tier = "core"
requires = ["arr1", "arr2", "arr4"]
leads_to = ["np18", "np21", "np22"]
summary = "Make random code repeatable, turn uniform numbers into any distribution, and state the error of an estimate."
+++

**After this lesson you can** write random code that gives the same result twice, turn uniform numbers into numbers
of another distribution, and say next to every estimate how far off it probably is.

## Start with a guess

`rng.random(2)` returns two random numbers between 0 and 1. Guess first; a wrong answer is fine.

::: predict
What are the two lines?

```python
import numpy as np

def two_numbers(rng):
    return rng.random(2).tolist()

a = np.random.default_rng(5)
b = np.random.default_rng(5)
print(two_numbers(a) == two_numbers(b))
print(two_numbers(a) == two_numbers(a))
```

`a` and `b` started from the same seed, so their first two numbers agree. In the second line `a` is asked twice, and
each call hands out the next numbers of its sequence: numbers 3 and 4, then numbers 5 and 6. A generator moves on
every time you use it.
:::

## A generator is a machine with a state

`np.random.default_rng(seed)` builds a **generator**: a machine that holds a hidden state. Every time you ask for a
number it computes one from the state and then changes the state. Nothing about it is truly random: the **seed**
chooses the starting state, and from there the whole sequence is fixed.

| the seed promises | the seed does not promise |
|---|---|
| the same calls in the same order give the same numbers | the same numbers after you insert, remove or reorder a call |
| a colleague with the same NumPy version can repeat your run | the same numbers in another NumPy version or another library |
| | a typical result: one seed is one draw of luck, so report several |

This is why a function that needs randomness should **take a generator as an argument**:

```python
import numpy as np

def jitter(x, rng):
    return x + 0.1 * rng.random(x.shape)   # same shape as x: every element gets its own number
```

The caller makes one generator at the start of the program, writes its seed to the log and passes the generator down. The
caller then decides whether the run is repeatable, a test can pass a generator with a known seed, and two calls in a row
get different numbers. A function that builds its own generator takes all three away.

::: quiz
A training loop calls this function once for every batch. All batches have the same shape.

```python
def add_noise(batch):
    rng = np.random.default_rng(0)
    return batch + rng.random(batch.shape)
```

What goes wrong?

- [ ] Nothing: the seed is fixed, so the run is repeatable :: It is repeatable. Now follow the second call: which state does its generator start from?
- [x] Every batch gets exactly the same noise :: Each call builds a new generator from seed 0 and takes its first numbers, which are always the same ones.
- [ ] The run cannot be repeated, because each call makes a new generator :: A new generator from the same seed starts in the same state. That makes the calls very repeatable.
- [ ] 0 is a poor seed, so the noise is of low quality :: `default_rng` scrambles the seed before use, so 0 is as good as any other seed.
:::

::: note Older code: np.random.seed
In older code you will see `np.random.seed(0)` followed by `np.random.rand(...)`. That uses one generator shared by the
whole program, so a library that draws a number changes yours. Several worker processes that all start from the same
seed have a similar problem: they produce the same "random" numbers. `rng.spawn(4)` gives four generators whose
sequences have nothing to do with each other, one for each worker.
:::

## A ruler from 0 to 1

`rng.random(n)` gives **uniform** numbers: every stretch of the interval from 0 to 1 gets a share of the numbers equal
to its length. 0 itself can occur, 1 cannot. That is all you need to imitate any other distribution.

Take three outcomes A, B, C with the probabilities 0.2, 0.5 and 0.3. Lay them **end to end on a ruler** from 0 to 1.
The right ends of the segments are the running totals, which `np.cumsum([0.2, 0.5, 0.3])` computes: 0.2, 0.7, 1.0.

```text
0       0.2                 0.7         1
|---A---|---------B---------|-----C-----|
             ^ u = 0.35 falls on B
```

Draw one uniform number and see on which segment it falls. A segment of length 0.5 catches half of all uniform numbers,
so B comes out half of the time. The lengths do all the work.

**Whose is the border?** A number can fall exactly on 0.2. Let every segment own its left end and not its right end:
A is 0 up to but not including 0.2, B starts at 0.2. This choice fits the numbers that `rng.random` returns. The
smallest one, 0, is the left end of the ruler and has an owner, and 1, which nobody owns, never occurs. An outcome with probability 0 is
a segment that ends where it starts: it owns nothing and can never be chosen, as it should be.

::: hand show=p,u,chosen mark=u[i] labels=p[kind]
The four outcomes A, B, C, D have the probabilities in `p`. Lay them end to end on a ruler from 0 to 1, in this order.
A segment owns its left end, not its right end. Take the numbers in `u` from left to right (the marker `i` shows whose
turn it is) and click the cell of `p` in whose segment the number falls. You are finished when every number in `u` has
been used. The same cell may be clicked more than once.

```python
import numpy as np

kind = ["A", "B", "C", "D"]
p = np.array([0.25, 0.5, 0.0, 0.25])
u = np.array([0.4, 0.0, 0.75, 0.25])
chosen = []
for i in range(len(u)):
    k = 0
    while u[i] >= p[: k + 1].sum():
        k += 1
    chosen.append(kind[k])  #! pick p[k]
```

The running totals are 0.25, 0.75, 0.75 and 1. The number 0.75 is the right end of B and of C, and neither owns it: it
belongs to D. The number 0.25 is the left end of B, so it is B's. C has no length and can never be hit.
:::

In code, "on which segment does it fall?" is a search in the sorted running totals, and NumPy's search has an argument
that settles the question of the border. The gym exercise on sampling (np18) will ask you to choose it. One more trap
waits there: running totals are rounded, so the last one can be a hair below 1 (ten times 0.1 adds up to
0.9999999999999999), and a uniform number may then fall off the end of the ruler.

## The same ruler for continuous values

A continuous value (a waiting time, a length) has no list of outcomes. It has a **density**: a curve whose area between
two points is the probability of landing between them. The running total becomes the **cumulative curve** `F(x)`, the
area to the left of `x`, which climbs from 0 to 1. The recipe has three steps:

1. **Accumulate**: write down `F(x)`, the probability of a value of at most `x`.
2. **Read it backwards**: solve `F(x) = u` for `x`.
3. **Push uniform numbers through** the result.

Example: a density that climbs like a ramp, `x / 2` for `x` from 0 to 2. The area to the left of `x` is a triangle with
base `x` and height `x / 2`, so `F(x) = x * x / 4`. Backwards: `x = 2 * sqrt(u)`.

```text
u     0      0.25    0.49    0.64    0.81    1
x     0      1       1.4     1.6     1.8     2
```

A quarter of the uniform numbers end up between 0 and 1, and three quarters between 1 and 2, where the ramp is high.
Why it works: `x` comes out below some value `v` exactly when `u` was below `F(v)`, and that happens with probability
`F(v)`. Check it on real numbers, then change the formula and see the shares move:

```python run
import numpy as np

rng = np.random.default_rng(0)
u = rng.random(10_000)                        # (10000,)
x = 2 * np.sqrt(u)                            # (10000,): values of the ramp
for left in (0.0, 0.5, 1.0, 1.5):
    inside = (x >= left) & (x < left + 0.5)   # (10000,): True or False
    print(left, "to", left + 0.5, " share", inside.mean())   # exact: 1/16, 3/16, 5/16, 7/16
```

::: predict
`u` holds 100 numbers spread evenly between 0 and 1: 0.005, 0.015, and so on up to 0.995. The values `x` lie between
0 and 10. How many of them are below 2.5?

```python
import numpy as np

u = (np.arange(100) + 0.5) / 100
x = 10 * u ** 2
print(int((x < 2.5).sum()))
```

`10 * u ** 2 < 2.5` means `u ** 2 < 0.25`, so `u < 0.5`: that is half of the numbers. 25 would be the answer if `x`
were spread evenly over 0 to 10. Squaring pushes small numbers together, so the values crowd near 0. To find a share,
always go back to `u`, where share and length are the same thing.
:::

## Averages, and how wrong they are

Many quantities are averages over something random: the expected score of a policy, the loss over all possible noise,
the area of an awkward shape. A probability is an average too: count 1 when the thing happens and 0 when it does not.
When you cannot compute such an average exactly, draw samples and average those. The result is an **estimate**, and with
another seed it would have been a slightly different number. How different?

The exact average of the ramp is 4/3. This block does the same experiment 500 times for each sample size and prints how
much the 500 averages scatter (their standard deviation, the typical distance from the middle):

```python run
import numpy as np

rng = np.random.default_rng(0)
for n in (10, 100, 1000, 10_000):
    x = 2 * np.sqrt(rng.random((500, n)))   # (500, n): 500 experiments of n samples each
    averages = x.mean(axis=1)               # (500,): one average per experiment
    print(n, round(float(averages.std()), 4))
```

It prints about 0.14, 0.048, 0.015 and 0.0046. **A hundred times as many samples make the error ten times smaller**: the
error of an average shrinks like `1 / sqrt(n)`. The rule in full:

```text
typical error of an average of n samples  =  s / sqrt(n)
s  =  standard deviation of a single value
```

You do not need 500 experiments to use it. One experiment already contains `n` single values, and their scatter tells
you `s`. The number `s / sqrt(n)`, with `s` measured from the samples themselves, is the **standard error**. To measure
`s`, take the distances from the average, square them, add them up, divide by `n - 1` and take the root. (Dividing by
`n - 1` and not by `n` makes up for the fact that the average was fitted to these same values. NumPy divides by `n`
unless you say `ddof=1`.)

::: trace
Four measurements, one estimate, one standard error. All the numbers can be worked out in your head.

```python
import numpy as np

values = np.array([4.0, 8.0, 4.0, 4.0])
n = len(values)
estimate = float(values.mean())
away = values - estimate
squares = away ** 2
s = float(np.sqrt(squares.sum() / (n - 1)))  #? s
error = s / n ** 0.5  #? error
n_for_a_tenth = n * 10 ** 2  #? n_for_a_tenth
```

The result is written "5 with a standard error of 1". A single value is typically 2 away from the average, the average
of four values is typically 1 away from the truth, and an error of 0.1 would take 400 values.
:::

How to read it: for a large sample, the estimate lies within one standard error of the truth in about 2 of 3
experiments, and within two standard errors in about 19 of 20. So an estimate without its standard error says little:
"0.86 against 0.83" may be a discovery or noise.

::: quiz
An average over 500 random samples has a standard error of 0.2. You need a standard error of 0.05. About how many
samples does that take?

- [ ] 1000 :: You took the root of 4 and doubled the samples. Go the other way: which factor on n has 4 as its root?
- [ ] 2000 :: Four times as many samples make the error only sqrt(4) = 2 times smaller.
- [x] 8000 :: The error must become 4 times smaller, and it shrinks with the root of n, so n must grow 16 times.
- [ ] It cannot be said without seeing the values :: The scatter of the values is already contained in the 0.2. It stays about the same when more samples are drawn.
:::

**When there is no formula.** `s / sqrt(n)` is for averages. For a median or a ratio, go back to the meaning: a standard
error is the scatter of the estimate over repeated experiments. You have only one experiment, so imitate the others.
Draw `n` positions at random with repetition, take the values at those positions as a new experiment, compute the
estimate again, and do this many times. The standard deviation of those estimates is the standard error. This is called
the **bootstrap**.

## Samples from the wrong distribution

Sometimes you can draw samples, but not from the distribution you care about. You can still use them if you know both
sets of probabilities. A sample that comes up twice as often as it should must count half, so its **weight** is

```text
weight  =  probability you want  /  probability you drew with
```

Take a four-sided die. You want averages for a fair one, and you have a loaded one:

| face | fair (wanted) | loaded (drawn with) | weight | times in 8 typical throws | face × weight × times |
|---|---|---|---|---|---|
| 1 | 1/4 | 1/8 | 2 | 1 | 2 |
| 2 | 1/4 | 1/8 | 2 | 1 | 4 |
| 3 | 1/4 | 1/4 | 1 | 2 | 6 |
| 4 | 1/4 | 1/2 | 1/2 | 4 | 8 |

The last column adds up to 20, and 20 / 8 = 2.5 is the average of a fair die. Without the weights the same throws
give 25 / 8, about 3.1. This is **importance sampling**.

People also do it on purpose. If you want the probability of something that happens once in a million, ordinary samples
never show it: the estimate is 0 and its standard error is 0 as well, which is confident and wrong. Drawing from a
distribution in which the event is common, and weighting each sample down, gives a useful answer.

It fails when the two distributions hardly overlap. A few samples then carry huge weights and decide the whole average,
and an outcome that you never draw cannot be repaired by any weight.

::: quiz
You need averages for a fair coin (heads with probability 0.5). Your samples come from a bent coin that shows heads with
probability 0.8. Which weight does each sample that shows heads get?

- [ ] 1.6 :: That is 0.8 / 0.5. It would make heads count even more, although the bent coin already shows too many of them.
- [x] 0.625 :: Wanted divided by drawn: 0.5 / 0.8. Heads come up too often, so each counts less than 1. Tails get 0.5 / 0.2 = 2.5.
- [ ] 0.3 :: A difference does not correct a frequency. Ask by which factor heads come up too often.
- [ ] 1, because the outcome itself is the same on both coins :: The outcome is the same, but how often it occurs in your samples is not, and an average feels that.
:::

## What it costs

- **Drawing n uniform numbers and pushing them through a formula**: O(n) time and memory, without a Python loop.
- **Choosing among K outcomes**: O(K) once for the running totals, then O(log K) for each number, because a sorted array
  can be searched by halving.
- **Accuracy**: half the error costs 4 times the samples, one more correct digit costs 100 times.

## Your turn

::: arrange
Throw 100 000 random points into a square of side 1 and find the share that lies in the quarter circle of radius 1
around one corner. Print four times that share, rounded to one place: it is close to pi.

```python
import numpy as np
rng = np.random.default_rng(3)
points = rng.random((100_000, 2))
squared = (points ** 2).sum(axis=1)
inside = squared < 1
print(round(4 * float(inside.mean()), 1))
```
:::

::: exercise lvec09 complete
A density that climbs to a peak and falls again. The cumulative curve is given; read both of its halves backwards.
:::

::: exercise lvec10 write
A median with its standard error, for which there is no simple formula. The random positions are handed to you, so the
result is exact.
:::

::: explain
Model A scores 71.2 and model B scores 71.9. Each number is an average over 25 random test episodes. Why can you not
conclude yet that B is better, which number would you ask for, and what would it cost to make that number ten times
smaller?
---
Both scores are estimates and would come out differently with other episodes, so a gap of 0.7 may be noise. Ask for the
standard error of each average (the standard deviation of the episode scores divided by the root of 25), or better of
the difference between the models. If it is about as large as the gap, nothing has been shown. The error shrinks with
the root of the number of episodes, so ten times smaller takes 100 times as many: 2500 per model.
:::

## How to recognise it

"Sample from ..." with only uniform numbers allowed is the ruler: accumulate, then read backwards. "Estimate ..." or
"what is the expected ..." is an average over samples, and the follow-up question is always about its error, so give the
standard error before you are asked. "The samples come from another policy or model" is a case for weights.

If the exact answer is a short sum or a known formula, compute it: random samples are the tool for when you cannot. In
the gym, np18 (Sampling: Inverse CDF, Categorical, Gumbel-Max, Box–Muller) builds the samplers, np21 (Monte Carlo and
Importance Sampling) puts errors and weights into code, and np22 (The Epps–Pulley Normality Statistic) averages over
samples and over random directions, with a generator passed in as an argument.
