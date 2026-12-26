+++
id = "bits1"
title = "Bits: numbers as rows of switches"
minutes = 45
tier = "deep"
requires = ["cost1"]
leads_to = ["alg81", "alg93"]
summary = "Read a whole number as a row of switches, test and change single switches with masks, and say what XOR and `x & (x - 1)` are good for."
+++

**After this lesson you can** read a whole number as a row of switches, test, set, clear and flip a single
switch with a mask, explain what XOR and `x & (x - 1)` do, and cut a result to a fixed width in Python.

## Start with a guess

Before any explanation, try the question below. A wrong guess is fine: these three operators look like
arithmetic and are not, and a guess shows where your expectation differs.

::: predict
`&`, `|` and `^` are operators on whole numbers. Work out the three numbers this program prints.

```python
print(6 & 3, 6 | 3, 6 ^ 3)
```

In binary, 6 is `110` and 3 is `011`. Each operator compares the two numbers digit by digit. `&` gives a 1
where both have a 1: `010`, which is 2. `|` gives a 1 where at least one has a 1: `111`, which is 7. `^` gives
a 1 where exactly one has a 1: `101`, which is 5. If you answered 216 for the last one: `^` is not "to the
power of" in Python. That is `**`.
:::

## A number is a row of switches

A computer stores a whole number as a row of **bits**: switches that are either off (0) or on (1). Every switch
is worth twice as much as its neighbour on the right: 1, 2, 4, 8, 16 and so on. The number is the sum of the
switches that are on. Writing a number this way is called **binary**.

```text
worth        128   64   32   16    8    4    2    1
position       7    6    5    4    3    2    1    0

13             0    0    0    0    1    1    0    1       8 + 4 + 1
200            1    1    0    0    1    0    0    0       128 + 64 + 8
```

Positions are counted from the right and start at 0, so the switch at position k is worth 2ᵏ. "Bit k" means
the switch at position k. A switch that is on is called **set**, a switch that is off is called **clear**, and
the **lowest** switch is the one at position 0.

Python reads and writes binary:

| you write | you get | what it is |
|---|---|---|
| `0b1101` | `13` | a number, written in binary in your code |
| `bin(13)` | `'0b1101'` | a string, with no zeros in front |
| `format(13, "08b")` | `'00001101'` | a string of 8 digits, with zeros in front |
| `int("1101", 2)` | `13` | a number, from a string of binary digits |

Binary and decimal are two ways to write the same number down: `0b1101 == 13` is `True`.

Run this. Then change `0b1101` to a number of your own below 256, so that 8 digits are enough, and check the
row against the table of worths above.

```python run
x = 0b1101
print(x, bin(x), format(x, "08b"), int("1101", 2))

for k in range(8):                        # the number in which only switch k is on
    print(k, 2 ** k, format(2 ** k, "08b"))
```

## Five operators that work on every switch at once

`&`, `|` and `^` put two numbers one above the other, switch over switch, and work out each position of the
result from the two switches at that position alone. Nothing is carried from one position to the next.

```text
 a  b      a & b     a | b     a ^ b
 0  0        0         0         0
 0  1        0         1         1
 1  0        0         1         1
 1  1        1         1         0

            both    at least   exactly one:
                      one      "are they different?"
```

The same on two whole rows:

```text
      0110 1100   108          0110 1100   108          0110 1100   108
    & 0000 1111    15        | 0000 1111    15        ^ 0000 1111    15
      ---------                ---------                ---------
      0000 1100    12          0110 1111   111          0110 0011    99
```

- **`a & b`, AND:** on where both are on. Everyday use: keep the switches you ask about and switch off the
  rest. In the picture, `& 0b1111` keeps the four lowest switches. `x & 1` keeps the lowest one alone, so it is
  1 for an odd number and 0 for an even one.
- **`a | b`, OR:** on where at least one is on. Everyday use: switch on, whatever was there before. In the
  picture, `| 0b1111` switches the four lowest on.
- **`a ^ b`, XOR** (short for "exclusive or"): on where exactly one is on, which is where the two rows differ.
  Everyday use: flip. In the picture, `^ 0b1111` turns the four lowest switches over and leaves the others.
- **`x << k`, shift left:** every switch moves k places to the left, and zeros come in on the right. Each place
  doubles the number, so `x << k` is `x * 2**k`. Everyday use: `1 << k` is the number in which only switch k
  is on.
- **`x >> k`, shift right:** every switch moves k places to the right, and the k lowest ones fall off. The
  result is `x // 2**k`. Everyday use: halving, and bringing switch k down to position 0, where `& 1` can read
  it.

```text
 5          0000 0101
 5 << 3     0010 1000     40, which is 5 * 8
 40 >> 2    0000 1010     10, which is 40 // 4
```

**What they cost.** For numbers of ordinary size each of these operators is one step, O(1). They are among
the cheapest things a processor can do.

::: predict
Work out the four values this program prints.

```python
print(int("10110", 2), 5 << 2, 44 >> 2, format(9, "06b"))
```

`10110` is 16 + 4 + 2 = 22. Shifting 5 two places to the left doubles it twice: 20. Shifting 44 two places to
the right halves it twice: 11. And 9 is 8 + 1, which is `1001`, written with six digits: `001001`. If you had 7
or 10 for the second value: a shift does not add its right-hand side, and it does not double once. Every place
is one factor of 2.
:::

## Masks: four recipes for one switch

A **mask** is a number whose switches mark the positions you want to work on. For the single position k, the
mask is `1 << k`. Four recipes cover everything that can be done to one switch:

```python
x = 0b0110
k = 3
mask = 1 << k                   # only switch k is on: 0b1000

is_on = (x & mask) != 0         # test:  keep switch k alone, and see whether anything is left
x = x | mask                    # set:   on, whatever it was
x = x & ~mask                   # clear: off, whatever it was
x = x ^ mask                    # flip:  on becomes off, off becomes on
```

In the clear recipe, `~mask` is the mask with every switch turned over: off at position k and on everywhere
else. AND with it keeps every switch of `x` except switch k.

Set and clear do nothing to a switch that is already as you want it. Other spellings do not have that
property. `x + mask` sets the switch only when it was off: when it was on, the addition carries into the next
position. `x ^ mask` and `x - mask` clear it only when it was on. So choose the recipe by what you mean: "make
sure it is on", "make sure it is off", or "change it".

There is a second way to test: `(x >> k) & 1` brings switch k down to position 0 and reads it. The result is
the number 1 or 0.

::: trace
`row` is `x` written with 8 binary digits. Each recipe changes exactly one switch: find it in `row` before you
answer.

```python
x = 0b00100110
row = format(x, "08b")
is_on = (x & (1 << 3)) != 0     # test switch 3
x = x | (1 << 3)                # set switch 3
row = format(x, "08b")  #? row
x = x & ~(1 << 1)               # clear switch 1
row = format(x, "08b")  #? row
x = x ^ (1 << 5)                # flip switch 5
row = format(x, "08b")  #? row
x = x ^ (1 << 5)                # flip switch 5 again
row = format(x, "08b")
print(row, is_on)
```

Switch 3 was off, so the test said `False`, and the set recipe then switched it on. The two flips of switch 5
cancelled: the row after the second flip is the row before the first.
:::

::: quiz
Switch 3 of a whole number `x` is the switch worth 8. Which expression is `True` exactly when that switch is
on?

- [ ] `(x & 3) != 0` :: 3 is `0b011`, so this mask picks switches 0 and 1, and switch 3 is not among them. The mask for position k is `1 << k`, not k itself.
- [x] `(x & (1 << 3)) != 0` :: Right. `1 << 3` is `0b1000`, the mask with only switch 3 on, and AND keeps that one switch of `x`.
- [ ] `(x >> 3) == 1` :: The shift brings switch 3 down to position 0, but the higher switches come down with it. For `x = 24`, which is `0b11000`, it compares 3 with 1 and says `False`, although switch 3 is on. The `& 1` is missing.
- [ ] `(x | (1 << 3)) != 0` :: OR switches the position on, whatever it was, so the result is never 0 and this is `True` for every `x`. OR sets. AND tests.
:::

## `x & (x - 1)`: switch off the lowest switch that is on

Subtracting 1 does something very regular to a row of switches. The lowest switch that is on goes off, the
switches below it, which were all off, go on, and nothing above it changes. It is what happens in decimal when
5000 becomes 4999. AND-ing the result with the number itself then keeps only what both rows have:

```text
 x              0101 1000     88
 x - 1          0101 0111     87     the lowest 1 went off, the zeros below it went on
 x & (x - 1)    0101 0000     80     x without its lowest 1
```

Two uses, both asked for in interviews.

**Is x a power of two?** The powers of two are 1, 2, 4, 8 and so on: the numbers with exactly one switch on.
Take that one switch away and nothing is left, so the test is `x > 0 and (x & (x - 1)) == 0`.

**How many switches are on?** Take the lowest one away until the number is 0, and count the rounds. The loop
makes one round for each switch that is on, however many positions lie between them.

::: trace
`row` is `x` in binary, and `below` is `x - 1` in binary. The new `row` keeps a 1 only where `row` and
`below` both have one.

```python
x = 0b01011010
row = format(x, "08b")
count = 0
while x != 0:
    below = format(x - 1, "08b")
    x = x & (x - 1)
    row = format(x, "08b")  #? row
    count += 1
print(count)
```

Four switches were on, and the loop ran four times. Each round removed the lowest 1 and left the others where
they were. Python has shortcuts for this count, `x.bit_count()` and `bin(x).count("1")`. Use them in real
code, and know the loop for an interview.
:::

::: quiz
How many times does the body of this loop run when `x` starts as `0b10010001`, the number 145?

```python
count = 0
while x != 0:
    x = x & (x - 1)
    count += 1
```

- [ ] 8 times, once for each position :: A loop that shifts `x` one place to the right in every round would do that. This one never looks at a switch that is off: each round removes one switch that is on, however many zeros lie below it.
- [ ] 145 times :: `x & (x - 1)` is not `x - 1`. Follow the values: 145 becomes 144, then 128, then 0.
- [x] 3 times :: Right. Each round switches off the lowest switch that is on, and three switches are on.
- [ ] Once :: After one round the result is 0 only when a single switch was on. Here two more are left: `0b10010000`.
:::

## XOR: "are these two bits different?"

Read `a ^ b` as a row of answers to one question, asked at every position: do `a` and `b` differ here? Three
facts follow from that reading.

- `a ^ a == 0`. A number differs from itself nowhere.
- `a ^ 0 == a`. A switch differs from 0 exactly when it is on.
- The order does not matter. `a ^ b == b ^ a`, and when three or more numbers are XOR-ed, they can be taken in
  any order and grouped in any way: the result is the same.

Together they say that XOR-ing with the same value twice changes nothing: `(a ^ b) ^ b == a`. You saw it in
the first trace, where two flips of the same switch cancelled.

XOR is also half of addition. Add two single bits:

```text
 0 + 0 = 00      0 + 1 = 01      1 + 0 = 01      1 + 1 = 10
```

The right-hand digit of each sum is the XOR of the two bits, and the left-hand digit, the carry, is their AND.
So XOR is addition without the carry.

::: predict
Work out the four values this program prints.

```python
a, b = 0b1100, 0b1010
print(format(a ^ b, "04b"), a ^ a, a ^ 0, (a ^ b) ^ b == a)
```

`1100` and `1010` differ at the two middle positions: `0110`. A number differs from itself nowhere: 0. XOR
with 0 changes nothing, and `0b1100` is printed as the number 12. The last one flips the switches of `b` in
`a` and then flips the same switches back: `True`.
:::

## Python's integers have no fixed width

In Java, and on most machines in C, an `int` is a row of exactly 32 switches, and what does not fit is dropped.
In Python the row is as long as the number needs: `1 << 100` is a number of 101 binary digits, and nothing is
lost. That is comfortable, and it has two consequences that surprise people.

**`~x` is negative.** `~` turns every switch over. That includes the endless zeros in front of the number,
which all become ones, and Python reads a row that starts with endless ones as a negative number. The rule is
`~x == -x - 1`: `~5` is `-6`, and `~0` is `-1`, the row of all ones. `bin` does not show these switches:
`bin(-6)` is `'-0b110'`, a minus sign and the digits of 6.

**For a fixed width, cut with a mask.** `x & 0xFF` keeps the 8 lowest switches of `x`, and `x & 0xFFFFFFFF`
keeps the 32 lowest. The prefix `0x` starts a number in base 16, where every digit stands for four switches and
`F` is `1111`. So `0xFF` is eight ones, 255, and `0xFFFFFFFF` is thirty-two ones.

```python run
print(~5, ~0)                                # -6 -1
print(bin(-6))                               # a minus sign, not the switches
print(format(~5 & 0xFF, "08b"), ~5 & 0xFF)   # the 8 lowest switches of ~5
print(-1 & 0xFF, -1 & 0xFFFFFFFF)            # all ones, cut to 8 and to 32 switches
print((200 + 100) & 0xFF)                    # what a counter of 8 switches shows after 200 + 100
print(1 << 100)                              # nothing overflows
```

When a problem speaks of "a 32-bit integer", Python will not cut for you. You write `& 0xFFFFFFFF` at the
places where the machine would drop the switches that do not fit.

::: quiz
What does `print(~5)` show in Python?

- [ ] `2` :: That turns over the three switches of `101` and gets `010`. But Python's integers do not stop after three switches: the zeros in front are turned over as well, and they all become ones.
- [ ] `250` :: That is the answer in a row of exactly 8 switches, `11111010`. Python gives it only when you cut to that width: `~5 & 0xFF`.
- [ ] `-5` :: `~` is not the minus sign. Try the rule on 0: turning over all the switches of 0 gives the row of all ones, which is -1, not 0.
- [x] `-6` :: Right. `~x` is `-x - 1`: with every switch turned over, the endless zeros in front have become endless ones, and Python reads that as a negative number.
:::

**A set in one number.** Give each of a few small things a position, and one whole number can stand for a set
of them: switch k is on when thing k is in the set. `|` is then the union of two sets, `&` is what they share,
and the test recipe asks "is k in the set?". Such a number is called a **bitmask**. It is a plain number, so
it can be the key of a dict or an index into a list, which a set cannot.

::: note Coming from Java or C++
The operators are the ones you know, with three differences. An `int` never overflows in Python, so nothing
wraps round at 32 or 64 switches unless you cut with a mask. There is no `>>>`: `>>` on a negative number keeps
it negative (`-8 >> 1` is `-4`), and to treat a number as unsigned you cut it first, with `x & 0xFFFFFFFF`.
And `&`, `|` and `^` bind more tightly than `==` in Python, the other way round from C and Java, so
`x & mask == 0` means `(x & mask) == 0` here. Write the brackets anyway: every reader is then sure.
:::

## Your turn

::: arrange
Build a function that returns 1 when the number of switches that are on in `x` is odd, and 0 when it is even.
Each round takes one switch away and flips a single bit of the result.

```python
def parity(x):
    odd = 0
    while x != 0:
        x = x & (x - 1)
        odd = odd ^ 1
    return odd

print(parity(0b1011), parity(0b1001), parity(0))
```
:::

::: exercise lbits01 complete
Two ideas of this lesson in a row: one operator that marks where two numbers differ, then the loop that counts
the switches that are on. Fill in the two lines.
:::

::: exercise lbits02 write
The four recipes with names on them. For each function, decide which recipe is right whatever state the switch
is in.
:::

::: explain
The test `x > 0 and (x & (x - 1)) == 0` is `True` exactly for the powers of two: 1, 2, 4, 8 and so on. Why
does it work, and why is the part `x > 0` needed?
---
A power of two has exactly one switch on. `x & (x - 1)` switches off the lowest switch that is on, so for a
power of two nothing is left, while any other positive number has a second switch higher up that survives.
Zero has no switch on at all, so `0 & (0 - 1)` is 0 as well, but 0 is not a power of two: `x > 0` rules it
out, together with the negative numbers.
:::

## How to recognise it

- **The statement talks about the binary form of a number**: "the number of 1 bits", "a power of two", "the
  lowest set bit", "a 32-bit integer". Think in rows of switches, and of `x & (x - 1)`.
- **A handful of yes-or-no facts have to be stored, combined or passed around**: flags, permissions, a small
  set. One number and the four mask recipes do it.
- **Something has to cancel or toggle**: on, off, on again. That is XOR and its three facts.
- **An operator or extra memory is forbidden**: "without `+`", "in O(1) extra space". The statement is pointing
  at the switches.

It does not apply when it only makes code harder to read. A set of strings or a list of booleans does the work
of a bitmask and says what it means. Reach for bits when the problem is about bits, or when one small number
is really needed.

Next, in the gym: alg81 has two short problems. The first comes apart with the three facts about XOR, and the
second asks for the number of switches that are on in every number from 0 to n, where earlier answers save the
loop. alg93 works at a fixed width of 32 switches: you cut with masks, and the addition table of single bits is
the start of its second half.
