+++
id = "vec3"
title = "Numbers too large, too small, too close"
minutes = 48
tier = "core"
requires = ["arr1", "arr2"]
leads_to = ["np02", "np03", "np24"]
summary = "Find the line of a formula that overflows, underflows or loses its digits, and rewrite it."
+++

**After this lesson you can** look at a formula and say which step will overflow, underflow or lose its digits, and
rewrite it so that the result stays right.

## Start with a guess

The program below multiplies 400 positive numbers. Guess first what it prints; a wrong answer is fine.

::: predict
What does this print?

```python
import numpy as np

p = np.full(400, 0.1)   # 400 probabilities of 0.1
print(p.prod() > 0)
```

The product is 1e-400 on paper, which is above 0. But the smallest number above 0 that a float64 can hold is about
5e-324, so the running product shrinks until it is stored as exactly 0. There is no error and no warning, and every
calculation that follows works with a wrong number.
:::

## What a float can hold

A float is a number in scientific notation with a **fixed number of digits** and a **limited exponent**: something like
`2.718281828459045 * 10 ** 0`. (Inside, the machine counts in powers of 2, but the picture is the same.) So there are
two limits, and the dtype decides where they lie:

| dtype | digits | largest | smallest above 0 | `exp(x)` is inf above | `exp(x)` is 0 below |
|---|---|---|---|---|---|
| `float64`, NumPy's default | about 16 | 1.8e308 | 5e-324 | x = 709.8 | about -745 |
| `float32`, usual in deep learning | about 7 | 3.4e38 | 1.4e-45 | x = 88.7 | about -104 |
| `float16` | about 3 | 65504 | 6e-8 | x = 11.1 | about -17 |

Look at the last two columns. The exponential function reaches the limits with quite ordinary inputs, and it is in
almost every formula that has to do with probabilities. Three things can go wrong:

- **Overflow**: the result is too large and becomes `inf`.
- **Underflow**: the result is too close to 0 and becomes `0`.
- **Rounding**: the result needs more digits than there are, and the last ones are dropped.

```python run
import numpy as np

x = np.array([709.0, 710.0, -745.0, -746.0])
print(np.exp(x))                              # float64
z = np.array([88.0, 89.0, -103.0, -104.0], dtype=np.float32)
print(np.exp(z))                              # float32: the same walls, much nearer
print(1e16 + 1 == 1e16)                       # the 1 is beyond the 16th digit
```

NumPy prints a RuntimeWarning for the overflow and goes on. Underflow and rounding pass in silence.

An infinity is still a usable value: `1 / inf` is 0, and `inf` is larger than every other number. The trouble starts
when a formula combines two such values. `inf - inf`, `inf / inf`, `0 / 0` and `0 * inf` have no sensible value, and the
result is **nan** ("not a number"). A nan spreads: every sum, product or mean that contains one is nan. So when a loss
is nan, the faulty line is usually earlier, where the first `inf` or `0` appeared.

::: predict
Three lines of output. Write a float with its point, as Python does: `2.0`. (The line with `seterr` switches the
warnings off.)

```python
import numpy as np

np.seterr(all="ignore")
big = np.exp(1000.0)
print(float(big))
print(float(1 / big))
print(float(big / big))
```

`exp(1000)` is far above 1.8e308, so it is `inf`. One divided by an infinity is 0. But `inf / inf` is not 1: the float
no longer knows how large each of the two numbers was, so the answer is `nan`. On paper the ratio is 1.
:::

## Habit 1: work with logs

The log undoes the exponential: `log(exp(x))` is x. So the log of a number is of moderate size even when the number is
not: `log(1e-400)` is about -921. And logs turn the operations that cause trouble into harmless ones:

```text
log(a * b)  = log(a) + log(b)         a product becomes a sum
log(a / b)  = log(a) - log(b)         a ratio becomes a difference
log(a ** k) = k * log(a)              a power becomes a product
a > b  exactly when  log(a) > log(b)  so the largest stays the largest
```

So the rule is: **take the log of each factor, add, and stay in logs as long as you can.** The first program of this
lesson becomes `np.log(p).sum()`, which gives -921.03. You leave the logs with `exp` only at the very end, and only if
the final result is a number that fits.

The trace below uses `log10`, the log to base 10, because it can be read off: `log10(1e-150)` is -150. In formulas you
will use the natural log, `np.log`, and everything works the same way.

::: trace
Two chains of three probabilities each. Follow `product` and `total`: they describe the same quantity.

```python
import numpy as np

p = np.array([1e-100, 1e-150, 1e-120])
q = np.array([1e-110, 1e-120, 1e-130])
logs = np.log10(p)
product, total = 1.0, 0.0
for i in range(3):
    product = product * p[i]  #? float(product)
    total = total + logs[i]
other_product = q.prod()
other = np.log10(q).sum()  #? float(other)
winner = "p" if total > other else "q"  #? winner
```

Both products ended at 0, so they cannot be compared any more. The logs, -370 and -360, still say that `q` is the more
likely chain, and by how much: a factor of 1e10.
:::

::: quiz
A program scores candidate sentences by multiplying the probabilities of their 600 words, each about 0.05, and picks the
candidate with `argmax`. It always picks the first candidate. Why?

- [ ] The products are rounded to 16 digits, and the candidates differ only after that :: Sixteen digits would be plenty to tell two products apart. Ask how large the products are.
- [x] Every product is 0.0, so all candidates tie :: `0.05 ** 600` is about 1e-781, far below the smallest float, and `argmax` returns the first of equal values. Sums of logs, here around -1800, can be compared.
- [ ] Every product is inf, so all candidates tie :: Multiplying by a number below 1 makes a product smaller, never larger.
- [ ] The first product is nan, and nan wins every comparison :: A nan needs something like `inf - inf` or `0 / 0`. Multiplying positive numbers below 1 never gives one.
:::

Formulas for probability densities are often handed over as logs for this reason. Sixty standard deviations from its
centre, the density of a bell curve is about `exp(-1800)`, which is stored as 0. Its log is about -1800, an ordinary
number. Two such densities can still be compared by subtracting their logs, when dividing them would be `0 / 0`.

One value needs care. `log(0)` is `-inf`, and in logs that is an honest value: it means "impossible", and `exp(-inf)`
gives back exactly 0. But `-inf - (-inf)` and `0 * -inf` are nan. If a term counts as nothing because its weight is 0,
pick out the terms with a positive weight first and calculate afterwards. Multiplying by 0 at the end does not remove an
infinity.

## Habit 2: subtract the largest before you exponentiate

Often you need shares: turn some scores x into positive numbers that add up to 1, by the formula

```text
share_i = exp(x_i) / (sum over j of exp(x_j))
```

This is called **softmax**. With the scores 1000, 1001 and 1003 every exponential is inf, and every share is
`inf / inf`. Yet the shares themselves are ordinary numbers. The way out is that `exp(x - c)` is `exp(x) / exp(c)`. If
you subtract the same c from all scores, the numerator and the sum are both divided by the same number `exp(c)`, and the
shares do not change at all. So you may choose c, and the largest score is the one to choose:

| x | exp(x) in a float | x - 1003 | exp(x - 1003) | share |
|---|---|---|---|---|
| 1000 | inf | -3 | 0.050 | 0.042 |
| 1001 | inf | -2 | 0.135 | 0.114 |
| 1003 | inf | 0 | 1.000 | 0.844 |
| sum | inf | | 1.185 | 1.000 |

Two things are guaranteed after subtracting the largest. No exponent is above 0, so nothing overflows. And one term is
exactly 1, so the sum can never be 0. A score far below the largest still underflows to a share of 0, and as a share
that is as good as exact.

It is not good enough if you take the log of that share next, as the usual loss for classification does.

::: quiz
Two scores are 0 and 1000. A program subtracts the largest score from both, computes the shares
`exp(x_i) / (sum over j of exp(x_j))` in float64, and then takes `np.log` of the first share. What does it get, and
what is the right value?

- [ ] It gets -1000, which is right :: The first share is `exp(-1000)` divided by a sum of about 1. What does a float64 store for `exp(-1000)`?
- [ ] It gets nan, and the right value is about -1000 :: Nothing overflows after the subtraction, so there is no `inf / inf`. Follow the first share: which value is stored?
- [x] It gets -inf, and the right value is about -1000 :: The share underflows to 0 and `log(0)` is -inf. In logs the answer is a difference: the score 0, minus the log of the sum, which is about 1000.
- [ ] It gets 0, and the right value is 0 too :: The share is stored as 0. Its log is something else.
:::

The remedy is habit 1 again: a share is a ratio, so its log is a difference. Work out that difference directly, and do
not pass through the share. The log of the sum needs the same subtraction inside, and what you subtracted comes back as
a plain addition: for the table above it is 1003 + log(1.185) = 1003.17. Putting these pieces together for whole tables
of scores, along any axis, is the gym exercise np02.

## Habit 3: do not subtract two nearly equal numbers

A float keeps a fixed number of digits, wherever they stand. Take a machine with 4 digits and the numbers 1.234567 and
1.234521. Both are stored as 1.235. Their difference comes out as 0, and the truth is 0.000046. The subtraction itself
was exact. The digits that mattered had been dropped before, and the subtraction removed the digits that agreed, so
only the error was left.

The classic case is a variance. It can be written as the mean of the squares minus the square of the mean, and as the
mean of the squared distances from the mean. On paper the two are equal. Here the spread is the same in every row, and
the variance is always 5:

```python run
import numpy as np

for start in (0, 1_000, 10_000, 30_000):
    x = start + np.array([1, 3, 5, 7], dtype=np.float32)
    by_squares = (x ** 2).mean() - x.mean() ** 2
    by_distance = ((x - x.mean()) ** 2).mean()
    print(f"start {start:6d}   by squares {by_squares:5.1f}   by distance {by_distance:4.1f}")
```

The squares of numbers around 10 000 are around 100 000 000. A float32 has 7 digits, so near that size it can only
represent every eighth whole number, and a difference of 5 is lost in the gaps. The second form subtracts first, while
the numbers are still small, and squares afterwards.

When you meet such a subtraction, look for another way to write it:

- `np.log1p(x)` is log(1 + x), and `np.expm1(x)` is exp(x) - 1, both accurate for x near 0;
- `sqrt(x + 1) - sqrt(x)` equals `1 / (sqrt(x + 1) + sqrt(x))`: at x = 1e16 the first form gives 0, the second 5e-9;
- subtract the mean (or another centre) before squaring, not after.

::: predict
Two lines of output. Ask yourself what `1 + x` is before the log is taken. Write a float as Python does: `2.0`, or
`3e-15` for a tiny one.

```python
import numpy as np

x = 1e-20
print(float(np.log(1 + x)))
print(float(np.log1p(x)))
```

`1 + 1e-20` needs 21 digits and is stored as exactly 1, whose log is 0. `log1p` receives x itself, with all its digits,
and for a tiny x the log of 1 + x is x to a very good approximation, so it returns 1e-20.
:::

The same limit explains why you compare floats with a tolerance (`np.isclose`, `np.allclose`) and not with `==`:
`0.1 + 0.2 == 0.3` is False, because each of the three was rounded.

## A small constant in the denominator

You will see `/ (something + 1e-8)` in a great deal of numerical code. It is honest when a 0 in the denominator is
**a real case with a known answer**. A column of a table may be constant: its standard deviation is 0 (or a rounding
error away from it), so are its distances from the mean, and `0 / (0 + 1e-8)` gives the 0 that you want.

It hides a mistake when the 0 should not be there. Suppose a probability `p` underflowed and someone writes
`np.log(p + 1e-12)` to get rid of the `-inf`. If the true log is -1000, the program now reports -27.6. The number looks
healthy, and it is wrong by a factor of 36. Worse, it stays -27.6 whether the truth is -50 or -5000, so nothing that
learns from this loss can notice an improvement.

Two checks before you write such a constant: say in one sentence when the denominator is 0 and what the result should be
then, and compare the constant with the size of the numbers and with the dtype. Added to values around 1e-6, 1e-8 is an
error of 1 per cent. In `float16`, 1e-8 is itself stored as 0 and protects nothing.

::: quiz
In which of these lines does the small constant hide a mistake?

- [x] `np.log(p + 1e-12)`, where `p` came out of an `exp` that sometimes underflows to 0 :: The true log is a large negative number and could have been computed without `exp`. The constant replaces it with -27.6, whatever the truth was.
- [ ] `(x - x.mean()) / (x.std() + 1e-8)`, where the column `x` may be constant :: When is the denominator 0, and what is the numerator then? A constant column becomes a column of zeros, which is the sensible answer.
- [ ] `v / (np.sqrt((v ** 2).sum()) + 1e-8)`, where the vector `v` may be all zeros :: A vector of zeros has no direction, and this keeps it at zeros. That is a real case with a sensible answer.
- [ ] `total / np.maximum(count, 1)`, where a group may be empty :: For an empty group the total is 0 as well, so the result is 0. The other groups are not changed at all.
:::

## What it costs

All of these rewrites are O(n), like the formulas they replace: one more pass to find the largest value, one log per
element. A log or an exp takes longer than a multiplication, and that is rarely what makes a program slow. Switching
from `float32` to `float64` doubles the memory and moves the limits further away. It does not remove them: `exp(1000)`
is inf in both.

To find the line where things go wrong, let NumPy stop there:
`np.seterr(over="raise", divide="raise", invalid="raise")` turns the warnings into errors.

## Your turn

::: arrange
Three candidate chains of 500 probabilities each are the rows of `p`. Print the number of the most likely row, the one
with the largest product.

```python
import numpy as np
p = np.full((3, 500), 0.1)
p[1] = 0.2
logs = np.log(p)
score = logs.sum(axis=1)
print(int(score.argmax()))
```
:::

::: exercise lvec05 complete
Quantities grow or shrink by a factor in every period, and you want the average factor per day. The product of all
factors may not fit into a float; the average does. Fill in the two steps that go through the logs.
:::

::: exercise lvec06 write
How likely is it that at least one of many rare events happens? The formula from the textbook answers 0. Find the two
places where it loses its digits.
:::

::: explain
To turn scores into shares, `exp(x_i)` divided by the sum of all `exp(x_j)`, one first subtracts the largest score from
all of them. Why does this not change the shares, and why the largest score and not, say, the mean?
---
Subtracting c from every score divides every `exp(x_i)` by `exp(c)`, and therefore also their sum, so the ratio stays
the same. With the largest score as c, no exponent is above 0, so nothing can overflow, and one term is exactly 1, so
the sum cannot be 0. After subtracting the mean, a score far above the mean would still have a large positive exponent
and overflow.
:::

## How to recognise it

Look for four things in a formula: an `exp` of something that is not bounded, a product over many factors, a `log` of
something that may have underflowed, and a difference of two numbers of similar size. The symptoms are a loss that is
`inf` or `nan`, a probability of exactly 0 or exactly 1, a variance that comes out negative. Say the remedy in the same
breath: stay in logs, subtract the largest, or rewrite the difference.

It is not a reason to put logs everywhere. A sum of a thousand moderate numbers in `float64` is fine as it is, and extra
transformations make code harder to read.

You are ready for np02 (stable softmax, log-softmax and logsumexp), then np03 (cross-entropy and its gradient) and np24
(the KL divergence between continuous densities, computed from log densities).
