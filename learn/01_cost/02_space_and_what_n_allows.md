+++
id = "cost2"
title = "Space, trade-offs and what n allows"
minutes = 35
tier = "core"
requires = ["cost1"]
leads_to = ["py13"]
summary = "Count extra memory as you count steps, trade one for the other, and read from the limit on n which growth class is fast enough."
+++

**After this lesson you can** say how much extra memory a function uses, say what "in place", "worst case" and
"amortised" mean, and read from the limit on n in a problem statement which growth class is fast enough.

A reminder of the two words this lesson builds on: **n** is the size of the input, usually the length of a list,
and a class such as **O(n)** or **O(n²)** names how a count grows as n grows.

## Start with a guess

::: predict
Two functions double the numbers in a list. Work out what the program prints. A wrong guess is fine: it shows
which of the two functions you had not looked at closely.

```python
def doubled(nums):
    out = []
    for x in nums:
        out.append(2 * x)
    return out

def double_in_place(nums):
    for i in range(len(nums)):
        nums[i] = 2 * nums[i]

a = [1, 2, 3]
b = doubled(a)
print(a, b)
double_in_place(a)
print(a, b)
```

`doubled` builds a second list and leaves `a` alone, so the first line shows both lists. `double_in_place` returns
nothing, and it still changes something: it writes into the list it was given, and `a` is that list. The
difference that matters here is memory. The first function asks for room for n more numbers. The second
needs the variable `i` and nothing else, however long the list is.
:::

## Extra space: count what the function allocates

So far you have counted steps, which measure time. Memory is counted in the same way. **Extra space** is the
memory a function allocates (asks for) beyond its input, written as a growth class in n. The input is not counted:
it is there whatever the function does.

| what the function holds | extra space |
|---|---|
| a few numbers, indices or flags (`i`, `total`, `best`) | O(1) |
| a new list or string of n items | O(n) |
| a slice such as `nums[a:b]` (a slice is a copy) | O(length of the slice) |
| a grid of n rows and n columns | O(n²) |

A function works **in place** when it changes the input itself and uses O(1) extra space. `double_in_place`, with
its single index variable, works in place. `doubled` uses O(n) extra space.

Two rules for counting:

- What counts is **the most memory held at one moment**, not what is returned and not what is left at the end.
- When the task asks for a new list as its result, nobody can avoid the O(n) for that list. Interviewers then
  usually mean the space besides the result. Say which of the two you are counting.

Three lines look as if they work in place and do not. Each stands inside a function that was given `nums`:

| the line | what happens |
|---|---|
| `nums = nums[::-1]` | builds a new, reversed list (O(n) extra) and gives it the local name `nums`; the caller's list is unchanged |
| `for x in nums: x = 2 * x` | changes the variable `x` only; to change the list, assign to `nums[i]` |
| `nums[:] = nums[::-1]` | does change the caller's list, but builds a full copy first: O(n) extra space, so not in place |

::: quiz
How much extra space (memory beyond the input list) does `total_of_squares` use, with n the length of `nums`?

```python
def total_of_squares(nums):
    squares = []
    for x in nums:
        squares.append(x * x)
    return sum(squares)
```

- [ ] O(1), because it returns a single number :: What is returned does not decide it. Look at what the function holds on the way there: how long does `squares` get?
- [x] O(n), because `squares` grows to n numbers :: Right. All n squares exist at the same moment, before `sum` reads them. Adding each square to a running total (`total += x * x`) needs one variable instead: O(1).
- [ ] O(1), because `squares` is thrown away when the function returns :: Space counts the most memory in use at one moment, not what is left at the end. How many numbers is the function holding when it reaches the `return` line?
:::

## Trading space for time

Extra memory is often what buys a faster solution. One worked example shows the trade.

*`nums` holds n different numbers, each of them between 0 and n. Exactly one number in that range is therefore
missing. Which one?* For `[3, 0, 1]` the answer is 2.

The version without extra memory tries every candidate and searches the list for it:

```python
def missing_slow(nums):
    for x in range(len(nums) + 1):
        if x not in nums:          # a hidden walk through nums: O(n)
            return x
```

`x not in nums` compares `x` with the items one by one, so each candidate costs up to n steps, and there are
n + 1 candidates: O(n²) time, O(1) extra space.

The second version pays memory to avoid searching again. It has three parts: **pay** for one flag for each
possible number, **fill** the flags in one pass, and **read** the answer from them.

```python
def missing_fast(nums):
    present = [False] * (len(nums) + 1)    # 1. pay: one flag for each possible number
    for x in nums:                         # 2. fill: one pass over the input
        present[x] = True
    for x in range(len(present)):          # 3. read: the first flag that is still False
        if not present[x]:
            return x
```

Here is `present` on `[3, 0, 1]`, one row per round of the fill loop:

| `x` | `present` afterwards |
|---|---|
| (start) | `[False, False, False, False]` |
| 3 | `[False, False, False, True]` |
| 0 | `[True, False, False, True]` |
| 1 | `[True, True, False, True]` |

The read loop finds the first `False` at position 2 and returns 2. Making the flags and two passes in a row
are about 3n steps: O(n) time. One list of n + 1 flags: O(n) extra space.

| version | time | extra space | at n = 100 000 |
|---|---|---|---|
| search the list again each time | O(n²) | O(1) | up to about 5 000 000 000 comparisons, no extra memory |
| one flag for each number | O(n) | O(n) | about 300 000 steps, and 100 001 flags (under 1 MB) |

This is the most common trade in interviews: **pay memory to remember, so that you do not have to search again**.
Later modules make the same trade with sets and dicts. Now and then an idea gets both: here, the sum of 0 to n
minus the sum of the list is the missing number, in O(n) time and O(1) extra space. Look for such an idea, and
do not count on finding one.

## Best case, worst case, average case

The same function, on two inputs of the same size, can take very different numbers of steps. A search from the
left is the clearest example:

```python
def find(nums, target):
    for i in range(len(nums)):
        if nums[i] == target:
            return i
    return -1
```

| case | which input of n items | comparisons | class |
|---|---|---|---|
| best | the target is the first item | 1 | O(1) |
| worst | the target is the last item, or is not there | n | O(n) |
| average | the target is there, equally likely at each position | about n/2 | O(n) |

The three cases are about **which input** of size n you get. The class says how each case grows with n. So "best
case O(1), worst case O(n)" is a complete and correct description of `find`.

::: predict
`comparisons` searches a list from the left and counts the items it compares with the target. Work out the three
counts.

```python
def comparisons(nums, target):
    count = 0
    for x in nums:
        count += 1
        if x == target:
            break
    return count

nums = [7, 3, 9, 4, 8]
print(comparisons(nums, 7), comparisons(nums, 8), comparisons(nums, 5))
```

7 is the first item: one comparison, the best case. 8 is the last item: five comparisons. 5 is not in the list,
and the only way to find that out is to compare it with all five items, so a missing target costs as much as the
last one. Both are the worst case.
:::

In an interview, a complexity with no other words means the **worst case**. There are three reasons:

- It is a promise. A worst-case bound holds for every input of that size.
- The tests will contain the bad input. Whoever wrote them chose inputs to make slow solutions fail.
- The average needs an assumption about which inputs are likely, and you rarely know that.

Name another case only when you say so: "O(n) in the worst case, and O(1) when the target is at the front".

::: quiz
An interviewer shows you `find` and asks "What is its time complexity?", with no other words. n is the length of
`nums`. Which answer is expected?

```python
def find(nums, target):
    for i in range(len(nums)):
        if nums[i] == target:
            return i
    return -1
```

- [ ] O(1), because it returns as soon as it finds the target :: That is the best case: the target happens to stand first. Which input of n items keeps the loop running longest?
- [ ] O(n/2), because on average the target is halfway along :: Two things. Half of n grows exactly as n does, so the factor is dropped and the average case is O(n). And a question with no other words is not about the average.
- [x] O(n), because the target may be last or missing :: Right. With no other words the question means the worst case, and the worst input makes the loop compare all n items.
- [ ] There is no answer until you know the input :: The count for one input depends on that input, yes. A complexity is a statement about every input of size n. Which case gives a promise that holds for all of them?
:::

## Amortised cost: expensive only now and then

The last lesson called `some_list.append(x)` "O(1) on average". Here is what that means.

A list keeps its items in one block of memory, with some spare room at the end. Most appends write into the
spare room: one step. When the room is used up, Python asks for a larger block and may have to copy every item
across: n steps for that one append. Then there is spare room again.

You can watch it. `sys.getsizeof(lst)` gives the size in bytes of the list's own block: a fixed header plus 8
bytes for each place, used or spare. Run this:

```python run
import sys

lst = []
last = sys.getsizeof(lst)
print(f"length {len(lst):3}: {last} bytes")
for i in range(100):
    lst.append(i)
    size = sys.getsizeof(lst)
    if size != last:                       # the block changed: the list had to grow
        print(f"length {len(lst):3}: {size} bytes")
        last = size
```

A hundred appends, and only about a dozen of them made the block grow. Between two printed lines every append
used room that was already there. Now change `100` to `10_000`: fewer than 50 of the 10 000 appends grow the
list, and the growing ones get further apart. That is the point. The new block is larger than the old one **in
proportion to its size** (by about an eighth in the usual Python), so the longer the list, the longer the
stretch of cheap appends before the next expensive one.

::: predict
This is a simplified model of a list that grows. When its block is full, it moves every item into a new block
twice as large, and `copies` counts the items moved. The program performs 8 appends. What does it print?

```python
capacity = 1                        # room in the current block
length = 0                          # items in the list
copies = 0
for _ in range(8):
    if length == capacity:          # no room left:
        copies += length            #   move every item to a new block ...
        capacity = 2 * capacity     #   ... that is twice as large
    length += 1                     # write the new item
print(copies, capacity)
```

The block is full at lengths 1, 2 and 4, so the copies are 1 + 2 + 4 = 7, and the last block has room for 8.
In all, 8 appends cost 8 writes and 7 copies: 15 steps, fewer than 2 for each append. Carry on to 1024 appends
and it is 1024 writes and 1023 copies. The single most expensive append gets more expensive as the list grows,
and the average does not.
:::

In this model, n appends never cost more than 3n steps together, wherever you stop. That is what **amortised
O(1)** means: one append can cost O(n), but n appends to a list that starts empty cost O(n) together, so the cost per
append, spread over the whole run, is constant. A real Python list grows by a smaller factor than 2. It copies more
often, and the same argument holds with a larger constant.

Amortised is not the same as average case. The average case assumes something about which inputs are likely.
The amortised cost assumes nothing: it is a promise about the total. In an interview say "`append` is amortised
O(1)", and count a loop of n appends as O(n).

## What n allows

A problem statement gives a limit on n, and when an interviewer does not, ask for one. With one rule of thumb,
that limit tells you which classes are fast enough before you write a line. First measure your own machine:

```python run
import time

n = 5_000_000
start = time.perf_counter()
total = 0
for i in range(n):
    total += i
seconds = time.perf_counter() - start
print(f"{n:,} rounds took {seconds:.2f} s: about {n / seconds:,.0f} rounds per second")
```

A laptop prints some tens of millions of rounds per second, and each round is two or three basic operations.
So the rule of thumb is: **Python performs roughly 10⁷ to 10⁸ simple steps per second.** It is an approximation,
not a measurement. Machines differ, and a step that runs inside a built-in such as `sum` or `sorted` is several
times faster than a line of your own loop.

Take a second or two as the time you have. Then:

| limit on n in the statement | a class that is fast enough | steps at that limit |
|---|---|---|
| up to about 20 | O(2ⁿ), exponential: the work doubles each time n grows by 1, as when you try every subset | 2²⁰ is about 1 000 000 |
| up to a few hundred | O(n³), three nested loops | 300³ = 27 000 000 |
| up to about 5 000 | O(n²) | 5 000² = 25 000 000 |
| 10⁵ to 10⁶ | O(n log n) or O(n) | 10⁶ × 20 = 20 000 000 |
| 10⁷ to 10⁸ | O(n), with very little work for each item | 10⁷ to 10⁸ |
| beyond, such as 10⁹ or 10¹⁸ | O(log n) or O(1) | log₂ of 10¹⁸ is about 60 |

Use the table in both directions. It rules plans out: all pairs with n = 100 000 is about 5 × 10⁹ pair checks,
which is minutes, so do not start writing it. And it tells you what is expected: a limit of n ≤ 20 suggests that
trying every combination is the intended solution, and a limit of 10⁵ says that the intended solution is O(n) or
O(n log n).

::: quiz
A problem statement says `1 <= n <= 200 000`. Your first idea compares every pair of items. What do you
conclude?

- [ ] It is fine: a computer performs billions of steps per second :: A processor does, counted in machine instructions. Python gets through roughly 10⁷ to 10⁸ simple steps per second. Work out the number of pairs for n = 200 000 and divide.
- [ ] It depends on the input, so write it and time it :: The limit tells you that inputs of that size will be tried, and the worst one counts. The estimate takes ten seconds and you can do it before you write anything.
- [ ] Too slow in Python only; in a faster language the same idea passes :: A faster language buys a constant factor, perhaps 50 times. Work out the number of pair checks for n = 200 000 and divide it by 50: does that fit into a second or two?
- [x] Too slow: about 2 × 10¹⁰ pair checks, so look for O(n log n) or O(n) :: Right. n²/2 is 2 × 10¹⁰, which is several minutes at best. The limit is telling you that a quadratic solution is not the intended one.
:::

::: note Coming from Java or C++
A Python `list` grows as `ArrayList` and `std::vector` do, and `append` has the same amortised O(1) cost as `add`
and `push_back`. Arguments are passed as in Java: the function receives a reference to the caller's list, so
writing `nums[i] = ...` changes the caller's list, and assigning `nums = ...` does not. Memory is larger than you
expect: a list holds 8-byte references, and every number is an object of its own, so `sys.getsizeof(lst)` counts
the block of references and not the numbers. The step budget is smaller as well: 10⁷ to 10⁸ steps per second is
10 to 100 times fewer than C++ manages.
:::

## Your turn

::: arrange
Build a function that swaps the first and the last item of a list in place, with one extra variable. The order
of the three lines in the body matters: a value that is about to be overwritten has to be saved first.

```python
def swap_ends(letters):
    first = letters[0]
    letters[0] = letters[-1]
    letters[-1] = first

word = ["a", "b", "c", "d"]
swap_ends(word)
print(word)
```
:::

::: exercise lcost03 complete
Reverse a list in place. The loop with its two indices is written for you. Fill in the swap, and the lines that
move the indices.
:::

::: exercise lcost04 write
Now a whole function that works in place. Every item moves, so decide which value you must save first and in
which direction to walk. One of the tests measures the memory your function allocates.
:::

::: explain
You have two correct solutions to a problem. The first uses two nested loops: O(n²) time and O(1) extra space.
The second first fills a list of n flags: O(n) time and O(n) extra space. The statement says n can be
1 000 000. Which one do you choose, and why? Name one situation in which the other is the better choice.
---
The second. At n = 1 000 000 the first needs about 10¹² steps, which is hours in Python, and the second needs a
few million steps and a list of a million flags, about 8 MB. Memory of that size is cheap, and time of that size
is not. The first is the better choice when n is small, a few thousand at most: it is fast enough there and needs
no extra memory. It is also the only choice when memory is so tight that a second list does not fit.
:::

## How to use it

Give both costs whenever you state a complexity: "O(n) time and O(n) extra space". When a statement says "in
place", "without extra memory" or "O(1) extra space", you may keep a few variables and nothing that grows with n:
no second list, no slice.

Read the limit on n first, and let the table choose the class you aim for. Give the worst case unless you say
otherwise, and say "amortised" when you count `append`.

The table does not apply when n is small in every test: then all classes are fast enough, and the clearest code
wins. And it is about time only. With n = 10⁸ numbers, an O(n) list of extra memory may itself be too much.

Next, use the step budget in the gym: py13 gives three correct functions and inputs of 10⁵ items. Work out why
each is too slow for that size before you change it.
