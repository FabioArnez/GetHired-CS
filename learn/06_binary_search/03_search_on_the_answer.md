+++
id = "bs3"
title = "Binary search on the answer"
minutes = 45
tier = "core"
requires = ["bs1", "cost1"]
leads_to = ["alg29", "alg30"]
summary = "When the answer is a number and one candidate is easy to check, binary-search the candidates."
+++

**After this lesson you can** recognise a problem that asks for "the smallest value that is enough" or "the
largest value that still works", write a function `feasible(x)` that answers yes or no for one candidate, check
that its answers switch only once as x grows, and binary-search the candidates in O(cost of `feasible` × log of
their range).

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
Three machines work side by side. The first finishes a job every 2 minutes, the second every 3 minutes, the
third every 7 minutes. An order of 10 jobs has to be finished. You are told one thing only: 13 minutes are
enough. Which statement is certain without any further calculation?

- [ ] 10 minutes are enough as well :: Less time can be too little, and here it is: in 10 minutes the machines finish 5 + 3 + 1 = 9 jobs.
- [x] 20 minutes are enough as well :: Yes. More time never takes a finished job away. So as the number of minutes grows, the answers to "is it enough?" run no, ..., no, yes, ..., yes.
- [ ] 13 minutes is the shortest time that is enough :: "Enough" does not mean "barely enough". Here 12 minutes are enough too: 6 + 4 + 1 = 11 jobs.
- [ ] Nothing: every number of minutes has to be checked on its own :: One answer does tell you about others. Think about what happens to the number of finished jobs when you add a minute.
:::

## The slow way: try every candidate

Here is the problem behind that question. *Machines work side by side. Machine i needs `per_job[i]` minutes for
one job, and starts the next job at once. What is the smallest whole number of minutes after which at least
`jobs` jobs are finished?*

Finding the best number of minutes directly is awkward. **Checking one number is easy.** In `t` minutes a
machine that needs `m` minutes per job finishes `t // m` jobs, so `t` minutes are enough when
`sum(t // m for m in per_job) >= jobs`: one pass over the machines.

The obvious solution checks t = 0, 1, 2, and so on, and stops at the first number that is enough:

```python
def shortest_time_slow(per_job, jobs):
    t = 0
    while sum(t // m for m in per_job) < jobs:
        t += 1
    return t
```

Its cost depends on the size of the **answer**, not on the size of the input. For machines of 2, 3 and 7
minutes and 10 jobs the answer is 12, and the loop makes 13 checks. For the same three machines and a billion
jobs the answer is 1 024 390 245 minutes, so the loop makes more than a billion checks, although the input is
four numbers.

## The idea: binary-search the candidates

Write the answers of the check under the candidates, for the machines of 2, 3 and 7 minutes and 10 jobs:

```text
minutes t          8    9    10   11   12   13   14   15
jobs finished      7    8    9    9    11   11   13   14
enough?            no   no   no   no   yes  yes  yes  yes
```

A run of "no" followed by a run of "yes": this is the row of answers of the boundary lesson. One thing is
different. There is no list. The positions are the candidates themselves, the numbers of minutes, and the test
is a calculation. The boundary loop does not mind: it only ever asks the test about `mid`.

Every solution of this kind has the same five steps.

1. **Name the candidate and its range.** The candidate is the number you are asked to choose: here `t`, the
   minutes. Its range goes from `lo`, which may be too small, to `hi`, which is surely enough.
2. **Write `feasible`.** A function that answers yes or no for one candidate. ("Feasible" means "can be done".)
3. **Check that it switches once.** Argue it in a sentence: "more minutes never finish fewer jobs".
4. **Search the boundary.** The first-true loop of the boundary lesson, on the candidates.
5. **Return the boundary.** It is the first candidate that is enough.

```python
def shortest_time(per_job, jobs):
    def feasible(t):                                    # 2. are t minutes enough?
        return sum(t // m for m in per_job) >= jobs     # 3. more minutes never finish fewer jobs

    lo, hi = 0, min(per_job) * jobs                     # 1. the candidates; hi is surely enough
    while lo < hi:                                      # 4. the boundary loop, on the candidates
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid                                    #    enough: mid could be the smallest
        else:
            lo = mid + 1                                #    not enough, nor is anything smaller
    return lo                                           # 5. the first candidate that is enough
```

`feasible` is defined inside `shortest_time`, so that it can read `per_job` and `jobs`. The upper end
`min(per_job) * jobs` is the time in which the fastest machine does all the jobs alone, so it is surely enough.

Here is the loop for the machines of 2, 3 and 7 minutes and 10 jobs. It starts with `hi = 2 * 10 = 20`:

| round | `lo` | `hi` | `mid` | jobs finished in `mid` minutes | enough? | move |
|---|---|---|---|---|---|---|
| 1 | 0 | 20 | 10 | 5 + 3 + 1 = 9 | no | `lo = 11` |
| 2 | 11 | 20 | 15 | 7 + 5 + 2 = 14 | yes | `hi = 15` |
| 3 | 11 | 15 | 13 | 6 + 4 + 1 = 11 | yes | `hi = 13` |
| 4 | 11 | 13 | 12 | 6 + 4 + 1 = 11 | yes | `hi = 12` |
| 5 | 11 | 12 | 11 | 5 + 3 + 1 = 9 | no | `lo = 12` |
| end | 12 | 12 | | | | return 12 |

Five checks where the slow way made 13. For a billion jobs the same loop makes 31 checks.

Now step through it with two machines. There is no list to shade this time: `lo`, `hi` and `mid` are plain
numbers of minutes. The view stops five times and asks where `lo` or `hi` will be after the next line.

::: trace
Two machines, 3 and 5 minutes per job, and 7 jobs to finish. `done` is the number of jobs finished after `mid`
minutes.

```python
per_job = [3, 5]
jobs = 7
lo, hi = 0, min(per_job) * jobs
while lo < hi:
    mid = (lo + hi) // 2
    done = sum(mid // m for m in per_job)
    if done >= jobs:
        hi = mid  #? hi
    else:
        lo = mid + 1  #? lo
print(lo)
```

Five checks for a range of 22 candidates. The loop never looked for the number 15 anywhere: it closed in on the
place where "not enough" turns into "enough".
:::

::: predict
`shortest_time` returns the smallest whole number of minutes in which machines that work side by side finish
`jobs` jobs. Machine i needs `per_job[i]` minutes for one job. What does this print?

```python
def shortest_time(per_job, jobs):
    lo, hi = 0, min(per_job) * jobs
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(mid // m for m in per_job) >= jobs:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(shortest_time([4], 3), shortest_time([1, 1], 5), shortest_time([5, 10], 4))
```

You do not need to trace the loop: it returns the first number of minutes that is enough, so work that number
out. One machine of 4 minutes needs 12 minutes for 3 jobs. Two machines of 1 minute finish 4 jobs in 2 minutes
and 6 in 3, so 5 jobs need 3 minutes. Machines of 5 and 10 minutes have finished 2 + 1 = 3 jobs after 14
minutes and 3 + 1 = 4 after 15.
:::

## Choose bounds that are safe

The loop can only return a number from `lo` to `hi`, and it never checks `hi` itself: `hi` plays the part that
`n` played in the boundary lesson, the answer when nothing below it passes. So:

- **`hi` must be a candidate that is surely enough.** Give a reason for it, as above: "the fastest machine alone
  needs this long". With a `hi` that is too small the loop returns `hi` all the same, a wrong answer without any
  error. For the machines of 2, 3 and 7 minutes and 10 jobs, `hi = 10` makes the function return 10, and 10
  minutes finish only 9 jobs.
- **`lo` must not be larger than the answer.** The smallest candidate that makes sense is always safe: 0 minutes
  here. Take care that `feasible` works for it. A candidate of 0 is fatal if `feasible` divides by it.
- **Generous is cheap.** Doubling the range costs one more round. If you cannot find a tight upper end, take a
  loose one that you can justify.

## What it costs

The loop makes about log₂ R rounds, where R is the number of candidates from `lo` to `hi`, and each round calls
`feasible` once. If one call costs O(n), the total is **O(n log R)** time. The search itself needs O(1) extra
space.

| R, the number of candidates | calls of `feasible`, at most |
|---|---|
| 1 000 | 10 |
| 1 000 000 | 20 |
| 1 000 000 000 | 30 |

Run both versions. Then change `300_000` to `3_000_000` and run again: the slow way takes ten times as long, and
the halving makes three more checks.

```python run
import time

def enough(per_job, jobs, t):
    return sum(t // m for m in per_job) >= jobs

def by_trying_every_time(per_job, jobs):
    t, checks = 0, 1
    while not enough(per_job, jobs, t):
        t += 1
        checks += 1
    return t, checks

def by_halving(per_job, jobs):
    lo, hi, checks = 0, min(per_job) * jobs, 0
    while lo < hi:
        mid = (lo + hi) // 2
        checks += 1
        if enough(per_job, jobs, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo, checks

per_job = [2, 3, 7]
jobs = 300_000
for search in (by_trying_every_time, by_halving):
    start = time.perf_counter()
    answer, checks = search(per_job, jobs)
    ms = (time.perf_counter() - start) * 1000
    print(f"{search.__name__}: {answer} minutes, {checks} checks, {ms:.2f} ms")
```

::: quiz
A function `feasible(x)` makes one pass over a list of 100 000 items. The candidates are the whole numbers from
1 to 1 000 000 000, and the answers of `feasible` switch once, from no to yes. A binary search on the
candidates finds the smallest x that passes. About how many items does it visit in total?

- [ ] About 30 :: That is the number of calls of `feasible`. Each call is a whole pass over the list, and that work counts too.
- [ ] About 100 000 :: That is one call of `feasible`. One call tells you about one candidate only, and the search needs one call per halving.
- [x] About 3 000 000 :: Right. A billion candidates can be halved about 30 times, and each of the 30 calls visits 100 000 items: O(n log R).
- [ ] About 100 000 000 000 000 :: That is a pass for every one of the billion candidates, the cost of trying them one by one. Halving the range needs far fewer calls.
:::

## When it fails: answers that switch more than once

The whole method rests on step 3. When `mid` fails, the loop throws away everything below `mid` without looking
at it. That is only right if nothing below `mid` can pass.

Run this. It prints the answers of two tests for a row of candidates. The first is the machine test. The second
belongs to another question that sounds as if it had the same shape: "the smallest number greater than 1 that
divides 15". Change `jobs`, `per_job` and `n` as you like: the first row always switches once, the second does
not.

```python run
per_job, jobs = [2, 3, 7], 10
times = range(8, 16)
print("minutes t     ", *[f"{t:3}" for t in times])
print("enough?       ", *["yes" if sum(t // m for m in per_job) >= jobs else " no" for t in times])

n = 15
print("candidate x   ", *[f"{x:3}" for x in range(2, n + 1)])
print("divides n?    ", *["yes" if n % x == 0 else " no" for x in range(2, n + 1)])
```

"The smallest x that passes" is not enough to justify a binary search. Ask the question of step 3 every time:
**if x passes, does every larger x pass too?** If you cannot argue that in a sentence, do not halve.

::: predict
This function is meant to return the smallest number greater than 1 that divides `n`. For 15 that number is 3.
Trace the loop with one row per round (`lo`, `hi`, `mid`). What does it print?

```python
def smallest_divisor(n):
    lo, hi = 2, n
    while lo < hi:
        mid = (lo + hi) // 2
        if n % mid == 0:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(smallest_divisor(15))
```

Round 1: `mid` is 8, which does not divide 15, so `lo = 9`. With that, the candidates 2 to 8 are gone, and the
3 with them. The next looks, at 12 and at 14, fail as well, and the loop ends at 15. Nothing crashed and the
result is even a divisor of 15, but it is not the smallest. The test says no, yes, no, yes, no, ..., yes along
the candidates: a "no" at `mid` proves nothing about the numbers below it.
:::

## The search turned round: the largest value that still works

Half of these problems ask for the other end: the largest value that still works. A worked example. *Return the
whole-number square root of `n`: the largest whole number `r` with `r * r <= n`, for `n >= 0`.* (Python has
`math.isqrt` for this. The example is here for the loop.)

Step 3 first: if `r * r <= n` holds for some `r`, it holds for every smaller `r`. The answers run yes, ..., yes,
no, ..., no, the wrong way round for the boundary loop. There are two ways to deal with that.

**Turn the test round.** This is the advice of the boundary lesson: the last yes stands right before the first
no. Search for the first candidate that is too large, and subtract one.

```python
def int_sqrt(n):
    lo, hi = 0, n + 1               # 1. candidates for "the first x whose square is too large"
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * mid > n:           # 2. the test, turned round: is mid too large?
            hi = mid
        else:
            lo = mid + 1
    return lo - 1                   # 5. one before the first candidate that is too large
```

The upper end is `n + 1`, because its square is surely larger than `n`. For `n = 30`:

| round | `lo` | `hi` | `mid` | `mid * mid` | too large? | move |
|---|---|---|---|---|---|---|
| 1 | 0 | 31 | 15 | 225 | yes | `hi = 15` |
| 2 | 0 | 15 | 7 | 49 | yes | `hi = 7` |
| 3 | 0 | 7 | 3 | 9 | no | `lo = 4` |
| 4 | 4 | 7 | 5 | 25 | no | `lo = 6` |
| 5 | 6 | 7 | 6 | 36 | yes | `hi = 6` |
| end | 6 | 6 | | | | return 6 - 1 = 5 |

**Or keep the test and change `mid`.** Let `lo` hold the best candidate that is known to work, move with
`lo = mid` and `hi = mid - 1`, and round `mid` **up**:

```python
def int_sqrt_up(n):
    lo, hi = 0, n                   # lo works; hi is the largest candidate
    while lo < hi:
        mid = (lo + hi + 1) // 2    # rounded up: mid is larger than lo
        if mid * mid <= n:
            lo = mid                # works: mid could be the largest
        else:
            hi = mid - 1            # too large, and so is everything above
    return lo
```

Both are correct. The first reuses a loop that you already trust. The second reads more directly, and its
`+ 1` is not optional: the boundary lesson showed that `lo = mid` with a `mid` that is rounded down can leave a
range of two candidates unchanged for ever. Choose one way and use it every time.

::: predict
`int_sqrt(n)` returns the largest whole number whose square is at most `n`. It finds the first number whose
square is too large, and returns the number before it. What does this print?

```python
def int_sqrt(n):
    lo, hi = 0, n + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * mid > n:
            hi = mid
        else:
            lo = mid + 1
    return lo - 1

print(int_sqrt(15), int_sqrt(16), int_sqrt(0), int_sqrt(10**12))
```

4 × 4 = 16 is too large for 15 and exactly right for 16, so the answers are 3 and 4. For 0 the range is 0 to 1:
0 is not too large, `lo` becomes 1, and the result is 1 - 1 = 0. For a million million the answer is a million,
found in about 40 rounds, because the range of candidates has that many halvings in it.
:::

## Running totals are a sorted list

One more place where a boundary hides. Suppose a program must pick one of three prizes at random, and the
prizes have weights 2, 5 and 3: prize 0 should come up two times in ten, prize 1 five times, prize 2 three
times. Lay out ten numbered tickets, 0 to 9, and give each prize as many tickets as its weight, in order:

| prize | weight | running total | tickets it owns |
|---|---|---|---|
| 0 | 2 | 2 | 0, 1 |
| 1 | 5 | 7 | 2, 3, 4, 5, 6 |
| 2 | 3 | 10 | 7, 8, 9 |

A running total, as in the hashing module, is the sum of the weights up to and including that row. Draw one
ticket, every ticket being equally likely. Its owner is **the first prize whose running total is greater than
the ticket's number**. Weights are never negative, so the running totals never fall: they form a sorted list,
and "the first position whose value is greater than r" is the boundary search of the first lesson of this
module. Building the totals costs O(n) once, and every draw after that costs O(log n). alg30 asks you to build
this.

::: quiz
To pick an index at random in proportion to the weights `[4, 1, 5]`, a program lays out ten numbered tickets,
0 to 9. Index 0 owns the first 4 tickets, index 1 the next ticket, index 2 the last 5. The running totals of the
weights are `[4, 5, 10]`. Ticket number 4 is drawn. Which index owns it, and which search finds that index?

- [ ] Index 0: the first running total that is greater than or equal to 4 :: Index 0 owns four tickets, and they are numbered 0, 1, 2 and 3. Ticket 4 is the fifth ticket. "Greater than or equal" is off by one here.
- [x] Index 1: the first running total that is greater than 4 :: Right. A running total is the number of tickets handed out so far, and the tickets are numbered from 0. So the owner of ticket r is the first index whose total is greater than r.
- [ ] Index 2: the index with the largest weight :: The largest weight owns the most tickets, 5 to 9, and wins most often. This particular ticket is not one of them.
:::

::: note Coming from Java or C++
Three things differ. Python's integers do not overflow, so `mid * mid`, `lo + hi` and an upper end such as
`10**18` are all safe. In Java or C++ a product like `mid * mid` overflows a 32-bit `int` from 46 341 upwards,
and you would use `long`. Second, `//` rounds down for negative numbers too: `-5 // 2` is -3, where Java and
C++ give -2 because they round towards zero. If a range of candidates includes negative numbers, the Java form
`(lo + hi) / 2` can therefore be equal to `hi`, and the loop never ends. The form `lo + (hi - lo) / 2` is safe
there. Third, a function defined inside another function, as `feasible` is, can read the variables of the
outer function without any extra syntax.
:::

::: note When the answer is not a whole number
For an answer such as a threshold or a temperature there is no "next candidate" to step to. Keep the idea and
change the loop: run a fixed number of rounds, for example 60, take `mid = (lo + hi) / 2`, and move with
`hi = mid` or `lo = mid`. Every round halves the distance between `lo` and `hi`, so 60 rounds make it about
10¹⁸ times smaller, which is finer than a Python float can tell apart.
:::

## Your turn

::: arrange
Build the function that returns the smallest whole number whose cube is at least `n`. The candidates are the
numbers 0 to `n`, and `n` itself is surely enough.

```python
def cube_root_up(n):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * mid * mid >= n:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(cube_root_up(27), cube_root_up(30))
```
:::

::: exercise lbs05 complete
The largest value that still works, with a check that is a pass over a list. The search loop and the outline of
the check are written for you. Fill in the heart of the check, the half to throw away, and what to return.
:::

::: exercise lbs06 write
Now all five steps on your own: the candidate and its bounds, `feasible`, the argument that it switches once,
the boundary loop, and the result.
:::

::: explain
A function must return the smallest number of minutes in which some machines finish a number of jobs. Each
machine needs at most 1 000 000 minutes per job, and there are at most 1 000 000 jobs. One colleague starts the
binary search with `hi = min(per_job) * jobs`, another with `hi = 10**18` "to be safe". Is the second bound
wrong? Compare what the two cost, and say what `hi` has to guarantee.
---
It is not wrong. `hi` has to be a candidate that is surely enough, because the loop never checks it and returns
it when nothing smaller passes. Here the fastest machine alone needs at most 10¹² minutes, so 10¹⁸ is surely
enough. It costs more rounds: about 60 calls of `feasible` where the tight bound needs at most 40. That is
less than twice the work, which is why a generous bound is acceptable and a bound that is too small is not.
:::

## How to recognise it

The problem asks for a number, not for a position: "the smallest capacity that is enough", "the shortest time
in which", "the largest distance such that it still", "make the largest share as small as possible". Three
things must hold. The answer lies in a range of numbers that you can bound. Checking one candidate is much
easier than finding the best one. And the answers of the check switch only once as the candidate grows. Say the
steps aloud in an interview: "I binary-search the capacity. `feasible` is one greedy pass, and a larger capacity
never hurts, so the first capacity that passes is the answer: O(n log R)".

It does not apply when the answers can switch back, as for the smallest divisor. And it is not needed when the
answer is a stretch of the input that a moving window can find in one pass, or when a formula gives the number
directly.

Next, use it under the clock in the gym: alg29 is a search for the smallest value that is enough, and alg30 is
the running-totals idea from the last section.
