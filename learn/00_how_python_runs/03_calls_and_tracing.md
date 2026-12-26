+++
id = "run3"
title = "Calls, loops and tracing by hand"
minutes = 35
tier = "core"
requires = ["run1"]
leads_to = ["py04"]
summary = "Trace loops and function calls on paper, and catch off-by-one errors before you run anything."
+++

**After this lesson you can** trace a loop and a chain of function calls on paper, one row per round, and find an
off-by-one error without running the code.

## Start with a guess

Try this question before you read on. A wrong guess is useful here, as the next section shows.

::: predict
Work out what this program prints.

```python
total = 0
for i in range(1, 5):
    total += i
print(total)
```

`range(1, 5)` produces 1, 2, 3 and 4. It stops **before** 5. So the total is 1 + 2 + 3 + 4 = 10. The usual wrong
answer is 15, which counts the 5 as well.
:::

## Reading is not tracing

The answer 15 comes from *reading* the program: "add up the numbers from 1 to 5". The answer 10 comes from
*tracing* it: doing what the interpreter does, one line at a time, and writing down every value. When you read,
you see what the author meant. Only when you trace do you see what the code does.

Tracing has four rules:

1. **One column per name.** Every name that changes inside the loop gets a column. Add a column for each list
   item that the body reads, and one for the test of an `if` when there is one.
2. **One row per round.** A round is one run of the loop body. Write the values as they are when the round ends.
3. **Write, do not remember.** Fill in every cell, including the ones that seem obvious. The bug is in a cell
   you would have skipped.
4. **Check the ends.** Look hardest at the first round, at the last round, and at what happens when the body
   never runs.

A worked example. This function counts how often a value is larger than the value just before it.
(`rises += 1` is short for `rises = rises + 1`.)

```python
def count_rises(nums):
    rises = 0
    for i in range(1, len(nums)):
        if nums[i] > nums[i - 1]:
            rises += 1
    return rises
```

Here is the trace of `count_rises([3, 5, 5, 2, 8])`. The list has 5 items, so `range(1, 5)` gives `i` the values
1, 2, 3 and 4:

| round | `i` | `nums[i - 1]` | `nums[i]` | larger? | `rises` |
|---|---|---|---|---|---|
| before the loop | | | | | 0 |
| 1 | 1 | 3 | 5 | yes | 1 |
| 2 | 2 | 5 | 5 | no | 1 |
| 3 | 3 | 5 | 2 | no | 1 |
| 4 | 4 | 2 | 8 | yes | 2 |

The function returns 2. Now check the ends. The first round compares positions 0 and 1, and the last round
compares positions 3 and 4, so every pair of neighbours is looked at exactly once. For an empty list, or a list
with one item, `range(1, len(nums))` produces nothing: the body never runs and the function returns 0, which
is right.

A table like this takes about a minute for a list of five items.

## `range` stops before its end

`range(start, stop)` produces `start`, `start + 1` and so on, and stops before it reaches `stop`. With one
argument it starts at 0. A third argument is the step from one value to the next.

| call | values | how many |
|---|---|---|
| `range(4)` | 0, 1, 2, 3 | 4 |
| `range(1, 4)` | 1, 2, 3 | 3 |
| `range(3, 3)` | none | 0 |
| `range(0, 10, 3)` | 0, 3, 6, 9 | 4 |
| `range(4, 0, -1)` | 4, 3, 2, 1 | 4 |

Two facts are worth knowing by heart. `range(start, stop)` produces `stop - start` values, or none when `stop`
is not larger than `start`. And `range(len(nums))` produces exactly the valid positions of `nums`, from 0 to
`len(nums) - 1`.

What it costs: `range` does not build a list. It hands out its numbers one at a time, so even
`range(1000000000)` needs almost no memory.

## Off-by-one errors

An **off-by-one error** is a loop that starts or stops one position away from where it should. It has three
shapes:

| shape | example | what you see |
|---|---|---|
| one round too few | `range(1, n)` where `n` itself should be included | the last value is never handled, and there is no error |
| one position too far | the body reads `nums[i + 1]` and `i` reaches `len(nums) - 1` | `IndexError` |
| one position too early | the body reads `nums[i - 1]` and `i` starts at 0 | no error: `nums[-1]` is the **last** item |

The third shape is the dangerous one. In Python a negative index counts from the end of the list, so `nums[-1]`
is legal, and the program carries on with the wrong item.

Run this. The two functions differ only in where the loop starts. They agree on the first list and disagree on
the second. A bug like that passes some tests and fails others, so you find it by tracing the first round, not
by trying a few inputs.

```python run
def count_rises(nums):
    rises = 0
    for i in range(1, len(nums)):
        if nums[i] > nums[i - 1]:
            rises += 1
    return rises

def count_rises_from_zero(nums):
    rises = 0
    for i in range(len(nums)):        # starts one position too early
        if nums[i] > nums[i - 1]:
            rises += 1
    return rises

for nums in ([1, 5, 3], [2, 5, 1]):
    print(nums, count_rises(nums), count_rises_from_zero(nums))
```

To choose the bounds of a loop, look at the indices that its body reads:

- **First round:** the smallest `i` for which every index in the body is 0 or more.
- **Last round:** the largest `i` for which every index in the body is at most `len(nums) - 1`.
- **Stop is last + 1:** write `range(first, last + 1)`, because `range` stops before its end.

For `count_rises` the body reads `nums[i - 1]` and `nums[i]`, and the three steps go like this:

- First round: `i - 1` must be 0 or more, so the first `i` is 1.
- Last round: `i` can be at most `len(nums) - 1`.
- Stop: `len(nums) - 1 + 1`, which is `len(nums)`.

That gives `range(1, len(nums))`.

::: quiz
This function should count the positions whose value is larger than the value just before. What happens in the
first round of its loop, when `i` is 0?

```python
def count_rises(nums):
    rises = 0
    for i in range(len(nums)):
        if nums[i] > nums[i - 1]:
            rises += 1
    return rises
```

- [ ] It raises `IndexError`, because there is no position -1 :: A negative index is legal in Python. Work out which item `nums[-1]` is in a list of three items.
- [ ] The round is skipped, because nothing comes before position 0 :: Python skips nothing on its own. `range(len(nums))` starts at 0, so the body runs with `i = 0`. Work out which item `nums[0 - 1]` is.
- [x] It compares the first value with the last one :: Yes. `nums[0 - 1]` is `nums[-1]`, the last item. No error is raised, and the count is one too high whenever the first value is larger than the last.
- [ ] It compares the first value with itself :: When `i` is 0, `i - 1` is -1, not 0. Work out which item of the list has index -1.
:::

## `enumerate`: position and item together

Often the body needs the position and the item. `enumerate(nums)` hands out both, as pairs: position 0 with the
first item, position 1 with the second, and so on. `for i, x in enumerate(nums):` ties `i` to the position and
`x` to the item in every round. A second argument changes where the counting starts; the items stay the same.

For `nums = [10, 20, 30]`:

| loop | round 1 | round 2 | round 3 |
|---|---|---|---|
| `for i in range(len(nums)):` | `i = 0` | `i = 1` | `i = 2` |
| `for x in nums:` | `x = 10` | `x = 20` | `x = 30` |
| `for i, x in enumerate(nums):` | `i = 0`, `x = 10` | `i = 1`, `x = 20` | `i = 2`, `x = 30` |
| `for i, x in enumerate(nums, start=1):` | `i = 1`, `x = 10` | `i = 2`, `x = 20` | `i = 3`, `x = 30` |

Use `for x in nums` when the body needs only the items, `enumerate` when it also needs their positions, and
`range` with an index when it looks at neighbours such as `nums[i - 1]`. The fewer indices you write, the fewer
off-by-one errors you can make.

::: predict
What does this print? Trace it with one column each for `i`, `x` and `total`.

```python
nums = [10, 20, 30]
total = 0
for i, x in enumerate(nums, start=1):
    total += i * x
print(total)
```

With `start=1` the count runs 1, 2, 3 while the items stay 10, 20, 30. So the total is 1 * 10 + 2 * 20 + 3 * 30
= 140. The answer 80 comes from counting 0, 1, 2, which is what `enumerate` does without `start`.
:::

## What a function call does

A call does five things, always in this order:

1. **Work out the arguments.** In the caller, each argument expression gives an object.
2. **Open a frame.** A **frame** is the workspace of one call: a fresh set of **local names**. Each parameter
   is tied to its argument object. Nothing is copied: a parameter is one more name for the caller's object.
3. **Run the body**, starting at its first line.
4. **Hand back one object.** `return x` ends the call at once and gives the object to the caller. If the body
   ends without reaching a `return`, the call hands back `None`.
5. **Close the frame.** Its local names are gone. The caller carries on where it stopped, with the returned
   object in place of the call.

Here is a function that calls another:

```python
def square(x):
    return x * x

def sum_of_squares(a, b):
    first = square(a)
    second = square(b)
    return first + second

print(sum_of_squares(3, 4))    # 25
```

The frames that are open at one moment form a pile, called the **call stack**. A call puts a new frame on top
of the pile, and a return takes the top frame off. Only the top frame runs. Every frame below it waits at the
line where it made its call. This is the pile while the second call of `square` is running:

```text
+----------------------------------------------------+
| square            x = 4                            |   <- on top: running, about to return 16
+----------------------------------------------------+
| sum_of_squares    a = 3    b = 4    first = 9      |   <- waiting at:  second = square(b)
+----------------------------------------------------+
| main program                                       |   <- waiting at:  print(sum_of_squares(3, 4))
+----------------------------------------------------+
```

And this is how the pile grows and shrinks over the whole run:

| step | what happens | the pile, top first |
|---|---|---|
| 1 | the main program calls `sum_of_squares(3, 4)` | `sum_of_squares`, main |
| 2 | `sum_of_squares` calls `square(3)` | `square` with `x = 3`, `sum_of_squares`, main |
| 3 | `square` returns 9 and its frame is closed; `first` is tied to 9 | `sum_of_squares`, main |
| 4 | `sum_of_squares` calls `square(4)`: a new frame with a new `x` | `square` with `x = 4`, `sum_of_squares`, main |
| 5 | `square` returns 16; `second` is tied to 16 | `sum_of_squares`, main |
| 6 | `sum_of_squares` returns 25, and `print` shows it | main |

Each call of `square` gets a frame of its own. The `x` of the first call is gone before the second call
starts. A local name cannot be seen from outside its frame: `sum_of_squares` cannot use `x`, and `square`
cannot use `first`.

When a program crashes, the error report that Python prints, the **traceback**, is this pile at the moment of
the crash, with the oldest frame first and the line that failed last.

Before you run the next program, write down the order in which its lines of output will appear. Then change
`square(b)` to `square(first)` and predict the output again before you run it.

```python run
def square(x):
    print("    square starts with x =", x)
    return x * x

def sum_of_squares(a, b):
    print("  sum_of_squares starts")
    first = square(a)
    print("  back in sum_of_squares: first =", first)
    second = square(b)
    print("  back in sum_of_squares: second =", second)
    return first + second

print("the main program calls sum_of_squares(3, 4)")
result = sum_of_squares(3, 4)
print("back in the main program: result =", result)
```

In that program the arguments were numbers. Now step through two calls that pass a list. Step 2 of the list
above said that a parameter is one more name for the caller's object: watch the caller's `data` while the
functions run.

::: trace
Every call gets a frame of its own, with its own `nums` and its own `total`. Watch how many frames are open at
once, and what happens to `data` in the main program when line 9 runs inside a function.

```python
def total_of(nums):
    total = 0
    for x in nums:
        total += x
    return total

def add_total(nums):
    total = total_of(nums)
    nums.append(total)  #? data
    return total

data = [2, 3]
first = add_total(data)
second = add_total(data)  #? second
print(data, first, second)
```

Three frames were open at once, and each had a name for the one list: `data` in the main program and a `nums`
in each function. The `append` on line 9 changed that list, so the caller saw the change. The names `total` and
`x` belonged to one call each and were gone when it ended: the second call of `total_of` started again from
`total = 0`, and it found three items because the first call of `add_total` had changed the caller's list.
:::

::: predict
Three different names in this program are called `x`. Trace it with one column per frame. What does it print?

```python
def double(x):
    return x * 2

def describe(x):
    x = double(x) + 1
    return x

x = 5
y = describe(x)
print(x, y)
```

The `x` of the main program is tied to 5, and no line of the main program moves it. The call `describe(x)` opens
a frame with its own `x`, also tied to 5. `double` gets a third `x` and hands back 10. Then `x = double(x) + 1`
moves the `x` of the frame of `describe` to 11, and that object is returned and tied to `y`. A name that is
assigned inside a function belongs to the frame of that call.
:::

## `print` shows, `return` hands back

`print(value)` writes text on the screen for a person to read. The program gets nothing back from it.
`return value` hands an object to the caller and shows nothing. The two are easy to confuse: when you try a
function at Python's interactive prompt, a returned value is shown on the screen as well, so both seem to do
the same thing.

::: predict
What does this program print? It prints two lines.

```python
def add_print(a, b):
    print(a + b)

def add_return(a, b):
    return a + b

x = add_print(1, 2)
y = add_return(1, 2)
print(x, y)
```

The first line, `3`, is printed during the call of `add_print`. That function has no `return`, so the call hands
back `None`, and `x` is tied to `None`. `add_return` shows nothing and hands back 3. The last line therefore
prints `None 3`.
:::

In the gym and in an interview, your function is judged by what it returns. A function that prints the right
answer and returns nothing has returned `None`.

The second thing to know about `return` is that it ends the call at once, also in the middle of a loop.

::: quiz
This function is meant to return `True` when every number in the list is positive. What does
`all_positive([4, -1, 6])` return?

```python
def all_positive(nums):
    for x in nums:
        if x > 0:
            return True
        else:
            return False
```

- [ ] `False`, because the list contains -1 :: That is what the function is meant to do. Trace what it does: in round 1, `x` is 4. Which line runs, and what does that line do to the call?
- [x] `True` :: Yes. In round 1, `x` is 4, so `return True` runs, and a `return` ends the whole call at once. The loop never reaches -1.
- [ ] `None` :: A call hands back `None` only when the body ends without reaching a `return`. Here the very first round reaches one.
- [ ] `[True, False, True]` :: A `return` does not collect results. It hands back one object and ends the call. Decide which `return` runs first.
---
The loop decides after one item. The repair has two parts: inside the loop, return `False` as soon as one item
fails; after the loop, return `True`, because by then every item has been looked at. With the buggy version an
empty list gives `None`, because the body never runs and the function ends without a `return`.
:::

## Why you trace by hand

If you take one habit from this module into an interview, take this one. An interview often gives you an editor
with no run button, and always an interviewer who wants to see how you check your work. Tracing covers both.
When the function is written, pick a small input of three or four items, draw the table and walk through it
aloud. Then do the same for an edge input: the empty list, a single item, or an answer that sits at the very
end.

Tracing finds what re-reading cannot. When you re-read, you see what you meant to write. When you trace, you see
what you wrote. It is also the fastest way to debug: the first row in which your table and your expectation
differ points at the line with the bug.

::: note Coming from C, C++ or Java
`for i in range(n):` is the loop `for (int i = 0; i < n; i++)`. Three habits mislead you here. Assigning to `i`
inside the body does not skip or repeat rounds, because the next round ties `i` to the next number from `range`
whatever you did to it. An index of -1 neither crashes nor reads stray memory: it reads the last item. And a
function with a missing `return` is not a compile error: it returns `None`, and the mistake shows up later,
somewhere else.
:::

## Your turn

::: arrange
Build the correct version of a function that returns `True` when every number in a list is positive. It must
look at every item before it can say `True`.

```python
def all_positive(nums):
    for x in nums:
        if x <= 0:
            return False
    return True

print(all_positive([4, 1, 6]), all_positive([4, -1, 6]), all_positive([]))
```
:::

::: exercise lrun05 complete
The loop body is written for you, and it reads `nums[i - 1]` and `nums[i + 1]`. Work out the first round and the
last round, and do not forget to hand the result back.
:::

::: exercise lrun06 write
Now on your own. Two names change from round to round, so trace your function on paper before you run the
tests.
:::

::: explain
A function works out the right number and ends with `print(result)`. Run by hand, it shows the right answer on
the screen, yet every test of the function fails. Why, and what does each test receive from the call?
---
`print` only writes text on the screen; it hands nothing to the caller. The body then ends without a `return`,
so the call hands back `None`, and the test compares `None` with the number it expected. Replacing
`print(result)` by `return result` hands the object back, and the caller can print it if it wants to.
:::

## How to recognise it

Draw a table and trace by hand:

- before you say "done" in an interview, on one ordinary input and one edge input;
- whenever a loop uses `i - 1`, `i + 1`, `len(nums) - k` or a `range` with two arguments: check the first and
  the last round;
- whenever a result is `None`: look for a way through the function that ends without a `return`, or for a
  `print` where a `return` should be;
- whenever an answer is nearly right: one too many, one too few, or right except for the first or the last
  item.

A table does not suit a large input. Shrink the input to three or four items with the same shape. And a trace
tells you whether the code is correct, not whether it is fast: counting steps is a topic of its own.

Next, in the gym: py04 asks for running totals and for the differences between neighbours. Each of its
functions makes one pass over a list, and you can now check the first and the last round of that pass on paper.
