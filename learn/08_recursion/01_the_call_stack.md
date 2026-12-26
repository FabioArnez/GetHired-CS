+++
id = "rec1"
title = "A function that calls itself: the call stack"
minutes = 40
tier = "core"
requires = ["run3"]
leads_to = ["py03"]
summary = "Read and write a function with one recursive call, and say what the call stack holds at any moment."
+++

**After this lesson you can** read and write a function that calls itself once, say what the call stack holds at
any moment of its run, and tell when a loop is the better choice.

## Start with a guess

Try this question before you read on. A wrong guess is fine: the usual wrong answer is what the next two
sections are about.

::: predict
The function `spell` calls itself. Work out what this program prints.

```python
def spell(n):
    if n == 0:
        return ""
    return spell(n - 1) + str(n)

print(spell(4))
```

`spell(4)` cannot finish its last line until `spell(3)` has handed back a string. `spell(3)` waits for
`spell(2)` in the same way, and so on down to `spell(0)`, which returns `""` without calling anything. Then the
waiting calls finish, the innermost first: `spell(1)` returns `"1"`, `spell(2)` returns `"12"`, `spell(3)`
returns `"123"` and `spell(4)` returns `"1234"`. The usual wrong answer is `4321`. The calls do start in the
order 4, 3, 2, 1, but each call adds its own number only after the call inside it has returned.
:::

## A call to the same function

A reminder from the lesson on calls: every call opens a **frame**, the workspace of that one call, with its own
local names. The frames that are open at one moment form a pile, the **call stack**. Only the top frame runs,
and every frame below it waits at the line where it made its call.

Nothing in those rules says that a function has to call a *different* function. When `spell(4)` calls
`spell(3)`, Python does what it does for every call: it opens a new frame, ties the parameter `n` of that frame
to 3 and runs the body from its first line. The code is the same, and the frame is new. A function that calls
itself is called **recursive**, and the technique is called **recursion**.

Why would you write one? Because many problems contain a smaller copy of themselves. Take the sum of the digits
of a number: for 472 it is 4 + 7 + 2 = 13. Two operators take a number apart: `472 % 10` is 2, the last digit,
and `472 // 10` is 47, the number without its last digit. Now look at what is left to do:

```text
digit sum of 472   =   digit sum of 47   +   2
```

The digit sum of 47 is the same problem on a smaller number. If someone handed you that answer (it is 11), one
addition would finish the job. That is the whole idea of recursion: **solve a smaller input of the same shape,
then add one step.**

The smaller input needs a still smaller one (47 needs 4), and that cannot go on for ever. It ends at an input
so small that the answer needs no help: a number with one digit is its own digit sum.

## The three parts of a recursive function

Every recursive function has the same parts. Learn their names, because you will look for them in every
recursion you read.

1. **Base case.** An input so small that the answer is known without a call. The function tests for it first.
2. **Smaller call.** The function calls itself on an input that is closer to the base case.
3. **One step.** It turns the answer for the smaller input into the answer for its own input.

Parts 2 and 3 together are called the **recursive case**.

```python
def digit_sum(n):
    if n < 10:                   # 1. base case: one digit is its own sum
        return n
    rest = digit_sum(n // 10)    # 2. smaller call: the number without its last digit
    return n % 10 + rest         # 3. one step: add the last digit
```

Here is the call stack during `digit_sum(472)`, one row per moment, with the top of the pile on the left:

| moment | frames of `digit_sum` on the stack, top first | what the top frame does |
|---|---|---|
| 1 | `n = 472` | not a base case: calls `digit_sum(47)` and waits |
| 2 | `n = 47`, `n = 472` | not a base case: calls `digit_sum(4)` and waits |
| 3 | `n = 4`, `n = 47`, `n = 472` | base case: returns 4 |
| 4 | `n = 47` with `rest = 4`, `n = 472` | returns 7 + 4 = 11 |
| 5 | `n = 472` with `rest = 11` | returns 2 + 11 = 13 |

Read the table downwards. The stack **grows** until the base case is reached (moments 1 to 3). Then it
**unwinds**: the frames are closed one by one, the newest first, and each hands its answer to the frame below
it (moments 3 to 5). At moment 3 three names `n` exist at once, and none disturbs the others, because every
call has its own frame.

The word "stack" is exact. A stack is a pile that you add to and take from at the top only, so the last thing
put on is the first to come off. Calls behave in that way: the call that started last finishes first.

Now step through another number. The drawing shows the calls as well: each call under the call that made it,
and the value it returned once it has finished. Three times the view stops and asks what a call is about to
return.

::: trace calls=digit_sum
Watch the frames. Each call gets an `n` of its own, and a call that has made a call waits at line 4 until the
answer comes back.

```python
def digit_sum(n):
    if n < 10:
        return n
    rest = digit_sum(n // 10)
    return n % 10 + rest  #? n % 10 + rest

print(digit_sum(52836))
```

Five frames were open when the base case returned 5. From then on no new call started: each waiting frame
received `rest`, added its own last digit and was closed. So the digits were added in the order 2, 8, 3, 6,
starting with the call that had waited for the shortest time.
:::

::: quiz
This program calls `digit_sum(4096)`. At the moment when the line `return n` runs, how many frames of
`digit_sum` are open, and what is `n` in them?

```python
def digit_sum(n):
    if n < 10:
        return n
    rest = digit_sum(n // 10)
    return n % 10 + rest

print(digit_sum(4096))
```

- [ ] One frame, with `n = 4` :: A call does not replace the call that made it. The caller is still waiting at the line `rest = digit_sum(n // 10)`, and so is the caller of that caller. Count the calls that have started and have not returned yet.
- [ ] Four frames, and `n` is 4 in each of them :: `n // 10` works out a new number for the new frame. It does not change the `n` of the frame that computes it. What is `n` in the frame of the very first call?
- [x] Four frames, with `n` = 4, 40, 409 and 4096 from the top down :: Yes. A call that is not a base case waits for the call it made, so all four are open at once, and each has its own `n`.
- [ ] Five frames: one for each digit and one more for the base case :: The base case is not an extra call. The call with `n = 4` is the one that runs `return n`. Count the values that `n` takes: 4096, 409, 40 and 4.
:::

## Before the call and after the call

A recursive call stands inside a function like any other call, and the lines after it run once it has
returned. So one function does its work at two different times. The lines **before** the call run on the way
down, while the stack grows. The lines **after** the call run on the way back, while the stack unwinds, and
they run in the opposite order: the deepest call first.

Write down the order of the lines you expect, then run this. The parameter `depth` counts the calls that are
waiting, and the program uses it to indent every line by its level. Then move the last `print` line of the
function to the line directly above the recursive call, predict again and run again.

```python run
def visit(n, depth):
    indent = "    " * depth                  # four spaces for every waiting call
    if n == 0:
        print(indent + "base case:", depth + 1, "frames of visit are open")
        return
    print(indent + "before the call, n =", n)
    visit(n - 1, depth + 1)
    print(indent + "after the call,  n =", n)

visit(3, 0)
```

`spell` in the opening question added its number after the call, which is why the numbers came out in
increasing order. `digit_sum` adds on the way back too.

::: predict
`show` prints once before its recursive call and once after it. Work out the four lines this program prints.

```python
def show(word, i):
    if i == len(word):
        return
    print(word[i])
    show(word, i + 1)
    print(word[i].upper())

show("ab", 0)
```

The first `print` of each call runs on the way down: `a`, then `b`. The call with `i = 2` is the base case and
prints nothing. The second `print` of each call runs on the way back, the deepest call first: `B`, then `A`.
A common wrong answer is `a`, `A`, `b`, `B`: that treats the recursive call as if it were finished at once,
when in fact everything the inner calls print comes between the two lines of the outer call.
:::

## How to write one: trust the smaller call

Reading a recursion means following it down and back up. Writing one is easier when you do **not** do that.
First **say the promise**: one sentence that says what the function returns for every input it accepts. Then
write the three parts, and in part 2 **trust the smaller call**: assume that it keeps the promise, and do not
follow it down in your head.

A worked example. *Return the largest value of a list that is not empty, without a loop and without `max`.* A
list is not a number, so what is a smaller input of the same shape? The part of the list from some position
to the end. That part gets shorter when the position moves to the right, so the function takes the position as
a parameter.

**The promise:** `largest_from(nums, i)` returns the largest of the values `nums[i]`, `nums[i + 1]` and so on to
the end of the list, for every valid position `i`.

```python
def largest_from(nums, i):
    if i == len(nums) - 1:                      # 1. base case: one value is left
        return nums[i]
    best_of_rest = largest_from(nums, i + 1)    # 2. smaller call: trust the promise for i + 1
    if nums[i] > best_of_rest:                  # 3. one step: nums[i] against the best of the rest
        return nums[i]
    return best_of_rest
```

Part 2 is where the trust goes. By the promise, `largest_from(nums, i + 1)` is the largest of everything after
position `i`. You do not ask how it finds that. Given that it does, part 3 is plainly right: the largest value
from `i` on is either `nums[i]` or the best of the rest.

You may trust the call because of a chain: the call for `i + 1` is right if the call for `i + 2` is right, and
so on, and the chain ends at the base case, which you can check by looking at it. That leaves three things for
you to check: the base case is right, the one step is right, and **every smaller call moves towards the base
case**. Here `i` grows by 1 with every call and the base case sits at `len(nums) - 1`, so it is reached.
"Smaller" describes the work that is left, not the argument: `i` gets larger while the part of the list that is
still to be looked at gets shorter.

A caller should not have to pass the 0. Give callers a function with the plain interface, which starts the
recursion:

```python
def largest(nums):
    return largest_from(nums, 0)
```

## What goes wrong: the base case is never reached

A recursion ends only if every chain of calls arrives at a base case. Two mistakes prevent that:

- **There is no base case**, or it stands after the recursive call, so it is never tested.
- **A call does not move towards the base case**: it passes over it (a test for `n == 0` when `n` goes down by 2
  from an odd number), or it passes on an argument that has not changed.

Then every call makes another call and the stack only grows. Python does not let it grow without limit. When
about 1000 frames are open, it stops the program with `RecursionError: maximum recursion depth exceeded`. The
limit is a setting of Python itself (`sys.getrecursionlimit()` shows it: 1000 unless someone changed it), so
that a recursion which never ends gives you an error to read and does not use up the memory of the machine.

::: predict
`halve` counts how often a number can be halved until 1 is left. The lines `try` and `except RecursionError`
catch that error, so the program carries on. Work out the two lines this program prints.

```python
def halve(n):
    if n == 1:
        return 0
    return 1 + halve(n // 2)

try:
    print(halve(8))
    print(halve(0))
except RecursionError:
    print("RecursionError")
```

8 → 4 → 2 → 1 is three halvings, so the first line is 3. For 0, `n // 2` is 0 again: the argument never
changes, the test `n == 1` never succeeds, and the stack grows until Python stops it at about 1000 frames. The
error starts in the deepest call and passes through all the waiting calls to the `except` line, which prints
its name. With the base case `n <= 1` the function would have returned 0 for an input of 0.
:::

## What it costs: depth is memory

**Time.** Count the calls, and multiply by the work that one call does outside its recursive call. `digit_sum`
makes one call for each digit and each call does a fixed amount of work, so a number of d digits costs O(d):
the steps grow in proportion to d. `largest_from` makes n calls for a list of n values: O(n).

**Space.** Every call that waits holds a frame, with its parameters and its local names. The largest number of
frames that are open at one moment is the **depth** of the recursion, and that many frames is extra memory:
memory beyond the input. `largest_from` is n deep, so it uses O(n) extra space, where a loop with one variable
for the best value so far uses O(1). In Python depth has a second price: at about 1000 frames comes the
`RecursionError`, also for a function that is correct.

**A hidden cost: a slice in every call.** A tempting way to make a list smaller is to cut off its first item:

```python
def total(nums):
    if len(nums) == 0:
        return 0
    return nums[0] + total(nums[1:])     # nums[1:] copies everything except the first item
```

A slice is a copy. The first call copies n − 1 items, the second n − 2, and so on: n(n − 1)/2 items in all, for
a job that needs n additions. Every copy also stays alive for as long as its call waits. Pass the list on
unchanged and move an index instead, as `largest_from` does. Then every call does O(1) work.

| the sum of a list of n numbers | time | extra space | n = 900 | n = 5 000 |
|---|---|---|---|---|
| recursion with `nums[1:]` | O(n²) | O(n²): the copies | 404 550 items copied | `RecursionError` |
| recursion with an index | O(n) | O(n): the frames | about 900 frames | `RecursionError` |
| a loop | O(n) | O(1) | one variable | no problem |

Run this. Both functions are correct, and the lists hold nothing but 1s, so each sum is the length of the list.
Then find, by trying, the longest list that the recursive version can still add up. It is a little under 1000.

```python run
def total_from(nums, i):
    if i == len(nums):
        return 0
    return nums[i] + total_from(nums, i + 1)

def total_loop(nums):
    result = 0
    for x in nums:
        result += x
    return result

for n in (10, 900, 5000):
    nums = [1] * n
    try:
        print(n, "recursion:", total_from(nums, 0))
    except RecursionError:
        print(n, "recursion: RecursionError, the list is longer than the stack may get deep")
    print(n, "loop:     ", total_loop(nums))
```

**So when is a loop the better choice?** In Python, whenever the recursion would be one chain as long as the
input: a walk along a list, a count from n down to 0. The loop does the same work with O(1) memory and without
a limit on the length. Recursion is the better choice when the depth stays small although the input is large,
because the data is nested or the work splits: lists inside lists (the next section), a range that is cut in
half again and again, trees (a later module). For those a loop needs a stack that you manage yourself, and the
recursive version lets the call stack do that work.

::: quiz
What is the time complexity of `total`, with n the length of `nums`?

```python
def total(nums):
    if len(nums) == 0:
        return 0
    return nums[0] + total(nums[1:])
```

- [ ] O(n): one call for each item, and each call does one addition :: The number of calls is right. Now open the last line: what does Python do to build `nums[1:]` from a list of 1000 items?
- [x] O(n²): every call copies the rest of the list :: Right. The slices hold n − 1, n − 2, ... items, about n²/2 copied items in all. Passing an index in place of a slice makes each call O(1) and the function O(n).
- [ ] O(2ⁿ): a function that calls itself doubles its work each time :: The work can double only when a call makes two calls. Count them here: how many calls does one call of `total` make?
- [ ] O(log n): the list gets smaller with every call :: It gets smaller by one item with every call, not by half. How many calls does a list of 1000 items need before it is empty?
:::

## Lists inside lists: where recursion earns its place

A list may hold lists, which may hold lists again: `[7, [7, 2], [[7], 4]]`. How often does 7 occur in it, at any
depth? One loop sees only the three items of the outer list. A loop inside a loop reaches one level further
down. No fixed number of loops inside each other handles "any depth".

Recursion does, because an inner list is **a smaller input of the same shape**. One new piece of Python is
needed: `isinstance(item, list)` is `True` when `item` is a list.

**The promise:** `count_value(items, target)` returns how often `target` occurs in the list `items`, at any
depth.

```python
def count_value(items, target):
    count = 0
    for item in items:                            # the loop goes across one list
        if isinstance(item, list):
            count += count_value(item, target)    # the recursion goes down into an inner list
        elif item == target:
            count += 1
    return count
```

Find the three parts. The smaller call is made once for every inner list, and by the promise it returns the
count for that whole inner list, whatever is nested in it. The one step is `count +=`. The base case is not
written as a test: a list without inner lists makes no call, and the loop does all the work.

The loop and the recursion share the work. The loop walks across one list, however long it is, and needs no
stack for that. A call goes one level down. So the depth of this recursion is the depth of the nesting, not
the number of items: a flat list of a million numbers needs one frame.

Here are the four calls for `[7, [7, 2], [[7], 4]]`, in the order in which they start:

| call | its `items` | frames open while it runs, top first | returns |
|---|---|---|---|
| A | `[7, [7, 2], [[7], 4]]` | A | 3 |
| B | `[7, 2]` | B, A | 1 |
| C | `[[7], 4]` | C, A | 1 |
| D | `[7]` | D, C, A | 1 |

Call B had returned, and its frame was closed, before call C started. Call A made two calls, so the calls no
longer form a single chain. The next lesson is about recursions of that kind.

Step through it on another list. Each time the view stops, a call into an inner list is about to be made. Do
not follow that call in your head: use the promise to say what `count` will be when it has returned.

::: trace calls=count_value
Watch how deep the stack gets, and compare that with the number of items and with the depth of the nesting.

```python
def count_value(items, target):
    count = 0
    for item in items:
        if isinstance(item, list):
            count += count_value(item, target)  #? count
        elif item == target:
            count += 1
    return count

print(count_value([[4, 1], 4, [[4]]], 4))
```

Four calls, one for each list, and never more than three frames of `count_value` open at once: the list is
nested three levels deep. The loop of the outer call walked across its three items without any new frame.
:::

::: predict
`weigh` has a second parameter, `level`, which every call passes down one larger. Trace it with one frame per
call. What does this program print?

```python
def weigh(items, level):
    total = 0
    for item in items:
        if isinstance(item, list):
            total += weigh(item, level + 1)
        else:
            total += item * level
    return total

print(weigh([1, [2, 3], [[4]]], 1))
```

The outer call has `level = 1` and counts the 1 once. The call for `[2, 3]` has `level = 2` and returns
(2 + 3) × 2 = 10. The call for `[[4]]` also has `level = 2`. It holds no number of its own, and it calls again
for `[4]` with `level = 3`, which returns 12. So the total is 1 + 10 + 12 = 23. Every frame keeps its own
`level`: when the call for `[2, 3]` has returned, `level` in the outer frame is still 1. A parameter sends
information down, and a return value sends it back up.
:::

::: note Coming from Java, C or C++
In those languages a recursion that goes too deep runs out of stack memory: a `StackOverflowError` in Java,
usually a crash in C and C++. Python counts its frames and raises `RecursionError`, an ordinary exception, at a
depth of about 1000. `sys.setrecursionlimit` moves the limit, but for a deep recursion that is one long chain
the safer habit is a loop. Python also never reuses the frame of a function whose last action is the recursive
call (there is no tail-call optimisation), so writing the call last saves no memory.
:::

## Your turn

::: arrange
Build a function that raises `base` to the power `exp`, a whole number that is 0 or more, with one recursive
call: the base case, the smaller call and the one step.

```python
def power(base, exp):
    if exp == 0:
        return 1
    smaller = power(base, exp - 1)
    return base * smaller

print(power(2, 10), power(5, 0))
```
:::

::: exercise lrec01 complete
The smaller call is written for you. Fill in the base case and the one step, and decide on which side the new
digit goes.
:::

::: exercise lrec02 write
Now on your own, with lists inside lists. Say the promise first. Then decide what the loop does and what the
recursion does.
:::

::: explain
A recursive function walks along a list of n numbers by passing an index, one call for each item. It is correct
and takes O(n) steps, as a loop would. Give two reasons to prefer the loop in Python, and say for which kind of
data recursion is the natural choice all the same.
---
Every call that waits holds a frame, so the recursion uses O(n) extra memory where the loop uses O(1). And
Python stops at about 1000 open frames, so on a list of a few thousand items the recursion fails with
`RecursionError` although it is correct. Recursion is the natural choice for data that is nested or that
branches, such as lists inside lists or trees: its depth is then the depth of the nesting, which is usually
small, and a loop would need a stack of its own.
:::

## How to recognise it

Think of recursion when the input contains smaller inputs of the same shape: a number without its last digit,
a list from the next position on, a list inside a list, a folder inside a folder. The strongest signal is
nesting to a depth that you do not know in advance. Phrases such as "at any depth", "inside each other" and
"and so on" point at it.

Before you write, say three things aloud: the promise, the base case, and why every call moves towards the base
case. In an interview, add the cost: "one call per level, so the stack is as deep as the nesting".

It is the wrong tool for a plain walk along a long list or a count from n down to 0. That is a chain of n
frames, and a loop does the same with one variable.

One more thing changes everything: a function that makes **two** calls for each input. Its calls form a tree,
not a chain, and their number can explode. That is the next lesson.
