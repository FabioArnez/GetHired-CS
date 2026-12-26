+++
id = "cost1"
title = "Counting steps"
minutes = 40
tier = "core"
requires = []
leads_to = ["py13"]
summary = "Count the steps of a piece of code as its input grows, name the growth in Big-O, and spot the line that hides a loop."
+++

**After this lesson you can** read a short piece of Python, count how its number of steps grows with the size of
the input, name that growth in Big-O notation, and spot a single line that hides a whole loop.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing here, and having tried first makes
the explanation stick.

::: predict
This function counts how often its innermost line runs. Work out what the program prints.

```python
def count(n):
    steps = 0
    for i in range(n):
        for j in range(n):
            steps += 1
    return steps

print(count(10), count(20))
```

For each of the n values of `i`, the inner loop runs n times, so the line runs n × n times: 100 times for n = 10
and 400 times for n = 20. A common wrong answer is `100 200`. The input became twice as large, and the work
became four times as large.
:::

## Count steps, not seconds

The time a program takes depends on the computer, on what else the computer is doing, and on the Python version.
So we do not measure seconds. We count **steps**. A step is one basic operation: one addition, one comparison,
one assignment, reading or writing one item of a list.

The count depends on the input, so we write it with **n, the size of the input**. Most often n is the length of
a list or of a string.

Here are three small functions on a list of n numbers, with their steps counted:

```python
def first(nums):
    return nums[0]                   # 1 step, whatever the length


def total(nums):
    result = 0                       # 1 step
    for x in nums:                   # n rounds ...
        result += x                  # ... of 1 step each
    return result                    # 1 step: n + 2 in all


def closest_gap(nums):               # the smallest difference between any two values
    n = len(nums)
    best = abs(nums[0] - nums[1])
    for i in range(n):               # every position i ...
        for j in range(i + 1, n):    # ... with every later position j
            gap = abs(nums[i] - nums[j])
            if gap < best:
                best = gap
    return best
```

`closest_gap` looks at every pair of positions once. There are n × (n − 1) / 2 pairs: each of the n items can be
paired with n − 1 others, and that way of counting meets every pair twice.

| n | `first` | `total`: n + 2 steps | `closest_gap`: n(n − 1)/2 pairs |
|---|---|---|---|
| 10 | 1 | 12 | 45 |
| 100 | 1 | 102 | 4 950 |
| 1 000 | 1 | 1 002 | 499 500 |

Read the table downwards. Each row has ten times as much input as the row above it. `first` does not notice.
`total` does ten times as much work. `closest_gap` does about a hundred times as much work. **How the count
grows** tells you more than the count itself, because the inputs that matter are the large ones.

From here on we count how often the innermost line runs. Each run is a fixed handful of basic operations, and a
later section shows with numbers why the size of that handful does not matter.

## Watch the count grow

Run this. Then add `2000` to the tuple in the last loop and run it again. Compare the row for 2000 with the row
for 1000: one column doubled, one became four times as large, and one went up by exactly 1.

```python run
def one_loop(n):
    steps = 0
    for i in range(n):
        steps += 1
    return steps

def two_nested_loops(n):
    steps = 0
    for i in range(n):
        for j in range(n):
            steps += 1
    return steps

def halving_loop(n):
    steps = 0
    while n > 1:
        n = n // 2        # keep half of what is left, rounded down
        steps += 1
    return steps

print("       n   one loop   halving loop   two nested loops")
for n in (10, 100, 1000):
    print(f"{n:8} {one_loop(n):10} {halving_loop(n):14} {two_nested_loops(n):18}")
```

## Name the growth: Big-O

The three columns grow in three different ways, and each way has a name. **Big-O notation** writes the name as
`O(...)`. For example `O(n²)`, read "order n squared", means: once n is large, the number of steps is at most
some fixed number times n². The fixed number is left out, for reasons that the next section shows with numbers.

Five growth classes cover almost every answer you will give in an interview:

| class | name | a plain example | when n doubles, the work |
|---|---|---|---|
| O(1) | constant | reading `nums[0]`, or `len(nums)` | stays the same |
| O(log n) | logarithmic | finding a page in a book by opening it in the middle and keeping one half, again and again | grows by one step |
| O(n) | linear | adding up a list | doubles |
| O(n log n) | "n log n" | sorting a list with `sorted(nums)` | a little more than doubles |
| O(n²) | quadratic | comparing every pair of items | becomes four times as large |

`log n` has a plain meaning: it is **the number of times you can halve n before you reach 1**. That number is 3
for n = 8 and 10 for n = 1024. For an n in between it is not a whole number (about 6.6 for n = 100), and a
halving loop that rounds down makes 6 rounds. Written in full it is log₂ n, the logarithm to base 2.

The same five classes in numbers:

| n | log₂ n | n | n × log₂ n | n² |
|---|---|---|---|---|
| 10 | 3.3 | 10 | about 33 | 100 |
| 100 | 6.6 | 100 | about 660 | 10 000 |
| 1 000 | 10.0 | 1 000 | about 10 000 | 1 000 000 |
| 1 000 000 | 19.9 | 1 000 000 | about 20 000 000 | 1 000 000 000 000 |

Look at the last row. For a million items, a logarithmic method needs about 20 steps and a quadratic one needs a
million million.

Strictly, O gives an upper limit, so a function that takes n steps is also O(n²). In an interview you always name
the smallest class that is true.

::: predict
Trace this on paper: write down the value of `n` after each round.

```python
def halvings(n):
    steps = 0
    while n > 1:
        n = n // 2
        steps += 1
    return steps

print(halvings(8), halvings(16), halvings(100))
```

8 → 4 → 2 → 1 is three halvings, and 16 needs only one more: doubling n adds a single step. For 100 the chain is
50, 25, 12, 6, 3, 1, which is six halvings, because `//` rounds down. A million needs 19 and a million million
needs 39. That is why O(log n) is almost as good as constant.
:::

## Why constants and small terms are dropped

Big-O keeps one term and drops everything else. That looks careless until you put numbers in.

**Smaller terms stop mattering.** Suppose a function performs n² + 3n + 5 steps: two nested loops, then a single
loop with three steps per round, and five steps of setting up.

| n | n² | 3n + 5 | share of the total that comes from n² |
|---|---|---|---|
| 10 | 100 | 35 | 74 % |
| 100 | 10 000 | 305 | 97 % |
| 1 000 | 1 000 000 | 3 005 | 99.7 % |

The largest term is soon almost everything, so the function is O(n²).

**Constant factors do not change the winner.** Function A performs 100 × n steps. Function B performs n² steps.

| n | A: 100n | B: n² | fewer steps |
|---|---|---|---|
| 10 | 1 000 | 100 | B, by 10 times |
| 100 | 10 000 | 10 000 | equal |
| 1 000 | 100 000 | 1 000 000 | A, by 10 times |
| 1 000 000 | 100 000 000 | 1 000 000 000 000 | A, by 10 000 times |

The factor 100 decides where the two meet. It does not decide who wins once n is large, and the gap keeps
growing. So A is O(n) with the 100 dropped, and B is O(n²). There is a second reason to drop the factor: it
depends on things outside the algorithm, such as the machine, the language and what you chose to call one step.

Keep two consequences in mind:

- **The same class does not mean the same speed.** 2n steps and n steps are both O(n), and the first still takes
  twice as long.
- **Big-O is not a running time.** It says how the step count grows, not how many seconds pass. On a small input
  the "worse" class can be the faster one, as B is below n = 100.

::: quiz
On a list of n items, function `f` performs 2n steps and function `g` performs n steps. Which statement is true?

- [ ] `f` is O(2n), which is a slower class than O(n) :: Double n and see what happens to each count: both double. A class describes only that growth, so a constant factor such as 2 is dropped. O(2n) and O(n) are one and the same class.
- [x] Both are O(n), but `f` takes twice as long :: Right. Big-O drops the factor 2 because it does not change how the work grows. The factor is still there when you run the code.
- [ ] Both are O(n), so they take the same time :: The class is the same, but a class is not a time. Compare the two step counts at n = 1000.
- [ ] `f` is O(n²), because it does n steps twice :: n steps done twice is n + n = 2n. For n² you need n steps done n times. At n = 1000 that is 2 000 against 1 000 000.
:::

## How to read code for cost

You can now count. Reading a function for its cost is the same counting, done in a fixed order. Learn the six
steps by name:

1. **Name n.** Say what grows: "n is the length of `nums`".
2. **Loops in a row add.** One loop after another: add their costs.
3. **Loops inside loops multiply.** A loop of n rounds whose body takes m steps costs n × m steps. So ask how many
   rounds the inner loop really makes: n, a fixed number, or a number that depends on the outer loop.
4. **Halving is log n.** A loop that halves what is left makes about log₂ n rounds.
5. **Open every line.** Is this line one step, or does Python walk through the data to carry it out? The next
   section is about this step.
6. **Keep the largest term.** Drop the constant factors and the smaller terms.

A worked example. The function counts the values above the average, and the pairs of values that differ by at
most 1.

```python
def report(nums):
    n = len(nums)                          # 1. name n: the length of nums
    total = 0
    for x in nums:                         #    a loop of n rounds
        total += x
    above = 0
    for x in nums:                         # 2. loops in a row add: n + n
        if x * n > total:                  #    (x is above the average)
            above += 1
    close = 0
    for i in range(n):                     # 3. loops inside loops multiply ...
        for j in range(i + 1, n):          #    ... but this inner loop depends on i
            if abs(nums[i] - nums[j]) <= 1:
                close += 1
    return above, close                    # 6. keep the largest term: O(n^2)
```

The inner loop does not make n rounds every time. Here is what it does for n = 5:

| `i` | values of `j` | inner rounds | rounds so far |
|---|---|---|---|
| 0 | 1, 2, 3, 4 | 4 | 4 |
| 1 | 2, 3, 4 | 3 | 7 |
| 2 | 3, 4 | 2 | 9 |
| 3 | 4 | 1 | 10 |
| 4 | none | 0 | 10 |

4 + 3 + 2 + 1 + 0 = 10, which is 5 × 4 / 2. For any n the sum 0 + 1 + ... + (n − 1) is n(n − 1)/2: the number of
pairs again. That is n²/2 − n/2, about half of n², and half of n² is still O(n²).

| part of `report` | rounds |
|---|---|
| first loop | n |
| second loop | n |
| nested loops | n(n − 1)/2 |
| in all | n²/2 + 1.5n, which is **O(n²)** |

In an interview you would say: "two passes and then all pairs, so O(n²) overall: the pairs dominate".

::: quiz
What is the time complexity of `spread`, with n the length of `nums`?

```python
def spread(nums):
    low = nums[0]
    for x in nums:
        if x < low:
            low = x
    high = nums[0]
    for x in nums:
        if x > high:
            high = x
    return high - low
```

- [ ] O(n²), because there are two loops over `nums` :: Two loops multiply only when one is inside the other. Check the indentation: where does the second loop stand?
- [ ] O(1), because each round does a single comparison :: One round is a fixed amount of work, yes. Now count the rounds: how many does each loop make on a list of n items?
- [x] O(n), because the second loop starts after the first has ended :: Yes. n rounds and then n more is 2n steps, and the constant 2 is dropped. Loops in a row add.
:::

::: quiz
What is the time complexity of `count_multiples`, with n the length of `nums`?

```python
def count_multiples(nums):
    count = 0
    for x in nums:
        for d in (2, 3, 5):
            if x % d == 0:
                count += 1
    return count
```

- [x] O(n), because 3 rounds is a fixed number :: Yes. The inner loop makes 3 rounds whatever the length of the list, so the total is 3n and the constant is dropped. Nested loops are quadratic only when both of them grow with n.
- [ ] O(n²), because a loop inside a loop is quadratic :: Loops inside loops multiply their numbers of rounds, so multiply them. The outer loop makes n rounds. How many does the inner one make, and does that change when the list gets longer?
- [ ] O(n³), because the inner loop runs 3 times :: The 3 is a factor, not a power. Multiply the rounds: n outer rounds of 3 inner rounds each.
:::

## The trap: a loop hidden in one line

Step 5, **open every line**, gets its own section, because this is where correct solutions most often turn out
to be too slow. Some lines look like one step and make Python walk through a whole list. In this table n is the
current length of the list or string.

| the line | what Python does to carry it out | cost |
|---|---|---|
| `x in some_list` | compares `x` with the items one by one, from the left | O(n) |
| `some_list.insert(0, x)` | moves every item one place to the right to make room | O(n) |
| `some_list[1:]`, `some_list[::-1]` | copies the items of the slice into a new list | O(length of the slice) |
| `min(some_list)`, `max(some_list)`, `sum(some_list)` | reads every item | O(n) |
| `s += ch`, where `s` is a string | may build a new string and copy all of `s` into it | up to O(n) |
| `some_list[i]`, `len(some_list)`, `some_list.append(x)` | no walk | O(1) |

`some_list.index(x)`, `some_list.count(x)` and `some_list.remove(x)` also walk the list: O(n). `append` is O(1) on
average; the next lesson explains the words "on average".

Each of these lines is fine when it runs once. The trap is to put one inside a loop. Then n rounds, each with a
hidden walk of up to n items, make O(n²), with a single `for` on the screen.

Both functions below return the items in reverse order, and both show one loop. Run the block. Each time n
doubles, the fast version takes about twice as long and the slow version about four times as long. Those two
ratios are how O(n) and O(n²) look on a clock.

```python run
import time

def newest_first_slow(items):
    out = []
    for x in items:
        out.insert(0, x)      # moves everything that is already in out
    return out

def newest_first_fast(items):
    out = []
    for x in items:
        out.append(x)         # one step
    out.reverse()             # one walk, once, at the end
    return out

for n in (10_000, 20_000, 40_000):
    items = list(range(n))
    for f in (newest_first_slow, newest_first_fast):
        start = time.perf_counter()
        f(items)
        print(f"n = {n:6}  {f.__name__}: {(time.perf_counter() - start) * 1000:8.2f} ms")
```

Count it to see why. When `out` holds k items, `insert(0, x)` moves all k of them. Over the whole loop that is
0 + 1 + 2 + ... + (n − 1) moves: the sum from the last section, n(n − 1)/2. The fast version makes n appends and
one walk of n items: about 2n steps.

::: quiz
What is the time complexity of `above_smallest`, with n the length of `nums`?

```python
def above_smallest(nums):
    out = []
    for x in nums:
        out.append(x - min(nums))
    return out
```

- [ ] O(n), because there is one loop and `append` is one step :: `append` is one step, and one loop is all you can see. Now open the other call in that line: how does `min` find its answer in a list of n items?
- [ ] O(2n): one pass for the loop and one pass for `min` :: That would be the count if `min(nums)` ran once, before the loop. Look at where the call stands: how many times does it run?
- [ ] O(n log n), because finding the smallest value needs a sort :: `min` does not sort. It walks the list once and keeps the smallest value it has met: n steps for every call.
- [x] O(n²), because `min` runs in every round :: Right. `min(nums)` reads all n items, and it runs in each of the n rounds. Moving it out of the loop (`smallest = min(nums)` first) makes the function O(n).
:::

One line of the table needs a warning. A string cannot be changed after it is made, so by the rules of the
language `s += ch` builds a new string, and copying the old one into it costs up to the length of `s`. In a loop
that is O(n²) in the worst case. The usual Python (CPython) can often avoid the copy when no other variable refers
to the string, so a timing may look linear. The language does not promise this. Collect the pieces in a list and
join them once at the end with `"".join(pieces)`: that is O(n), always.

::: note Coming from Java or C++
A Python `list` is an array of references, like `ArrayList` or `std::vector`: indexing is O(1), `append` is O(1)
on average, and inserting or removing at the front is O(n). `x in some_list` is `contains`, a linear scan.
Python strings are immutable as in Java, and `"".join(pieces)` plays the part of `StringBuilder`. One thing does
not transfer: a step in Python is often 10 to 100 times slower than the same step in C++. That is a constant
factor, so the classes are the same, but a wasteful class runs out of time at a much smaller n.
:::

## Your turn

::: arrange
Build a function that counts the pairs of positions `(i, j)` with `i < j` in a list of length n, and print the
count for n = 5 next to the formula.

```python
def count_pairs(n):
    steps = 0
    for i in range(n):
        for j in range(i + 1, n):
            steps += 1
    return steps

print(count_pairs(5), 5 * 4 // 2)
```
:::

::: exercise lcost01 complete
A program made of three loops in a row. The first part and the final sum are written for you. Fill in the two
formulas that carry the idea: a nested loop whose inner part is fixed, and one whose inner part grows.
:::

::: exercise lcost02 write
Now on your own, with a halving loop inside a loop. n goes up to a million million, so you have to count the
steps without performing them.
:::

::: explain
A colleague says: "My function is O(n) and yours is O(n²), so mine is faster on this list of 20 items." Why does
that not follow? And what do the two classes tell you?
---
Big-O describes how the number of steps grows as n grows. It is not a running time. It drops constant factors and
smaller terms, so on a small input the O(n²) function can need fewer steps: 100n steps against n² steps is 2 000
against 400 at n = 20. What the classes do tell you is that from some size on the O(n) function wins, by a margin
that keeps growing.
:::

## How to use it

Before you write code in an interview, say the cost of your plan aloud, in the order of the six steps: "n is the
length of the list; one pass, and inside it a scan of the list, so O(n²)". Saying it early is how you notice a
plan that is too slow while it is still cheap to change.

Signals of a hidden loop: `in` on a list or a string, `insert(0, ...)`, a slice, or `min`, `max`, `sum`, `count`
and `index`, whenever one of them stands inside a loop. When you are not sure, time the code at n and at 2n:
twice as long means linear, four times as long means quadratic.

Counting steps does not help when n is small and stays small. For a list that never holds more than ten items,
write the clearest code and do not think about classes.

Next, find the hidden loops under the clock in the gym: py13 gives you three functions that are correct and far
too slow.
