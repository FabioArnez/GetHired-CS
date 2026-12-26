+++
id = "run1"
title = "Names are labels, not boxes"
minutes = 30
tier = "core"
requires = []
leads_to = []
summary = "Know which object every name refers to: assignment ties a name to an object and never copies it."
+++

**After this lesson you can** say, for any line of a program, whether it changes an object or only moves a name,
and so predict what every name refers to afterwards.

## Start with a guess

Try the question below before you read any explanation. A wrong guess costs nothing, and having tried first makes
the explanation stick.

::: predict
Work out what this program prints.

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)
```

`b = a` did not copy the list. It made `b` a second name for the one list that `a` already referred to. `append`
changed that list, so the new item shows through both names. If you answered `[1, 2, 3]`, you pictured `a` and
`b` as two boxes with a list in each. Python has one list here, with two names tied to it.
:::

## The box picture, and where it breaks

Many people learn that a variable is a box with a value inside, and that `b = a` copies the content of box `a`
into box `b`. For the program above, that picture predicts two separate lists and the output `[1, 2, 3]`. Python
prints `[1, 2, 3, 4]`, so the picture is wrong.

Python works with two kinds of thing:

- An **object** is a piece of data in memory: the list `[1, 2, 3]`, the number `7`, the text `"hello"`.
- A **name** is a label tied to one object: `a`, `b`, `total`. You will also hear "variable". A name holds no
  data. It only says which object you mean.

**Assignment**, a line with `=`, ties the name on its left to the object on its right. It never copies the object.

```text
after  a = [1, 2, 3]         after  b = a                 after  b.append(4)

a -----> [1, 2, 3]           a ---+                       a ---+
                                  +--> [1, 2, 3]               +--> [1, 2, 3, 4]
                             b ---+                       b ---+
```

Two names tied to one object are called **aliases** of each other. There is one list in this program from start
to finish.

Because nothing is copied, `b = a` takes one step, however long the list is.

## Move a name, or change an object

A line can alter what your names show in only two ways. When you trace a program, decide for each line which of
the two it is. (A line such as `print(a)` is neither: it only reads.)

1. **Move a name.** A bare name stands on the left of `=`, as in `b = a`, `b = [9]` or `total = total + 1`.
   Python first works out the right-hand side, which gives one object, and then ties the name to that object. No
   object is changed. No other name is affected.
2. **Change an object.** The line reaches through a name into the object. It is either an assignment to a
   position, such as `b[0] = 7`, or a call of a method that changes its object, such as `b.append(4)`. (A
   **method** is a function that belongs to an object and is called with a dot.) The object is changed, and
   every name tied to it shows the change, because there is only one object.

Here are both kinds in one program:

```python
a = [1, 2]       # move a name: a is tied to a new list (call it list 1)
b = a            # move a name: b is tied to list 1 as well
b.append(3)      # change an object: list 1 becomes [1, 2, 3]
b = [9]          # move a name: b is tied to another new list (list 2); a stays on list 1
b.append(8)      # change an object: list 2 becomes [9, 8]
print(a, b)      # [1, 2, 3] [9, 8]
```

And here is its trace, one row per line. The objects have columns of their own, and the column of a name says
which object the name is tied to:

| after the line | kind | list 1 | list 2 | `a` | `b` |
|---|---|---|---|---|---|
| `a = [1, 2]` | move a name | `[1, 2]` | | list 1 | |
| `b = a` | move a name | `[1, 2]` | | list 1 | list 1 |
| `b.append(3)` | change an object | `[1, 2, 3]` | | list 1 | list 1 |
| `b = [9]` | move a name | `[1, 2, 3]` | `[9]` | list 1 | list 2 |
| `b.append(8)` | change an object | `[1, 2, 3]` | `[9, 8]` | list 1 | list 2 |

Copy this habit when you trace on paper: one column per object, one column per name.

Now step through a program of the same kind. Three of its lines change a list through `b` or `c`, and each
time the view first asks what `a` will show.

::: trace
Watch which names are tied to which list. Lines 3, 5 and 7 do not mention `a`. Decide each time whether `a`
shows the change all the same.

```python
a = [1, 2]
b = a
b.append(3)  #? a
c = b
c[0] = 7  #? a
b = [5]
b.append(6)  #? a
print(a, b, c)
```

Lines 3 and 5 changed an object, and `a` is one of the names tied to that object, so `a` showed both changes.
Line 6 moved the name `b` to a new list. From then on, a change made through `b` could not reach `a`.
:::

::: predict
Trace this on paper with one column for each list object and one for each name. What does it print?

```python
x = [5, 6]
y = x
x = [7]
y.append(8)
print(x, y)
```

Line 3 has a bare name on the left of `=`, so it moves the name `x` to a new list `[7]`. It does not touch the
list `[5, 6]`, and `y` is still tied to that list. Line 4 then changes that old list. If you answered
`[7, 8] [7, 8]`, you let `y` follow `x`: a name is tied to an object, never to another name.
:::

## Numbers and text follow the same rule

::: quiz
Why does this program print `10` and not `11`?

```python
a = 10
b = a
b = b + 1
print(a)
```

- [ ] Because `b = a` copies a number, although it does not copy a list :: No assignment copies, whatever the type. After line 2 there is one object `10` with two names tied to it. Ask what line 3 does to the name `b`.
- [x] Because `b = b + 1` ties the name `b` to a new object `11` :: Yes. The right-hand side is worked out first and gives a new object. Then the name `b` is moved to it. The object `10` and the name `a` are not involved.
- [ ] Because `b + 1` changes the object `10`, but only as seen through `b` :: An object has no separate view for each name. If the object `10` were changed, `a` would show the change too. Decide whether line 3 changes an object or moves a name.
---
You can ask of any line, whatever the type: does it move a name, or does it change an object? A number cannot be
changed in place: there is no `append` for `10`. So with numbers and text, every line you can write moves a name,
and picturing names as boxes that hold values happens to give the right output. With lists it does not, which is
why that picture survives until the first program with two names for one list.
:::

## Same value or same object: `==` and `is`

Two comparisons, two different questions:

- `a == b` asks: do the two objects have the **same value**? For lists that means the same length and equal
  items at every position.
- `a is b` asks: are `a` and `b` tied to the **same object**?

```text
a ---+
     +--> [1, 2, 3]          a == b  is True       a is b  is True
b ---+

c ------> [1, 2, 3]          a == c  is True       a is c  is False
```

Run this. Then change line 3 to `c = a` and run it again: all three names are now tied to one list, `a is c`
turns `True`, and the last line shows the 4 through `a` as well.

```python run
a = [1, 2, 3]
b = a            # a second name for the same list
c = [1, 2, 3]    # a new list with the same items

print(a == b, a is b)
print(a == c, a is c)

c.append(4)      # changes only the list that c is tied to
print(a, c)
```

What they cost: `is` takes one step. `==` on two lists compares them item by item, so it can take as many steps
as the lists are long.

Use `==` when you care about the value, which is nearly always. Use `is` when the question really is "the very
same object?", and for comparing with `None`, as in `if x is None:`. Do not use `is` to compare numbers or
text: whether two equal numbers are one object or two depends on how Python happens to save memory, and it
differs from case to case.

::: predict
What does this print? Draw the three names and the objects they are tied to first.

```python
p = [0, 0]
q = [0, 0]
r = q
r[0] = 5
print(p == q, q is r, p is q)
```

`r = q` makes `r` a second name for the list that `q` is tied to, so `r[0] = 5` changes that list: it is now
`[5, 0]` and no longer equal to the list of `p`. `q is r` is `True`, because both names are tied to one object.
`p is q` is `False`, and it was `False` from the start: the first two lines built two separate lists, which were
equal but never the same object.
:::

## A function call gives the object one more name

A function's **parameters** are the names in its `def` line. The **arguments** are the objects that the caller
passes. When the call starts, each parameter is tied to its argument. That is an assignment like any other:
nothing is copied, and for as long as the call runs the parameter is one more name for the caller's object.

```python
def add_zero(nums):
    nums.append(0)    # change an object: it is the caller's list

def start_again(nums):
    nums = [0]        # move a name: only the function's own name moves

data = [1, 2]
add_zero(data)
print(data)           # [1, 2, 0]
start_again(data)
print(data)           # [1, 2, 0]
```

```text
during add_zero(data)             during start_again(data), after  nums = [0]

data ---+                         data -----> [1, 2, 0]
        +--> [1, 2, 0]
nums ---+                         nums -----> [0]          (dropped when the call ends)
```

So a function can change a list that its caller passed, but only by changing the object. Moving its own
parameter to another object is invisible to the caller.

Passing a list to a function takes one step, however long the list is, because only a name is tied.

::: quiz
A program holds a list in `data` and wants a function to remove all its items. After which call is `data`
empty?

```python
def empty_a(nums):
    nums = []

def empty_b(nums):
    nums.clear()    # a list method: removes every item from the list
```

- [ ] After `empty_a(data)` only :: `nums = []` has a bare name on the left of `=`. Decide what a line of that shape acts on: the object, or the function's own name?
- [ ] After either of them :: They are two different kinds of line: one moves a name, the other changes an object. Decide which is which, and which of the two the caller can see.
- [x] After `empty_b(data)` only :: Yes. `nums.clear()` changes the object, and `data` is another name for that same object. `nums = []` only moves the function's own name; the caller's list keeps its items.
- [ ] After neither: a function works on its own copy of the list :: Nothing is copied when a function is called. The parameter is one more name for the caller's object, so a function can reach the caller's list. Look for the line that changes the object.
:::

## The same rule inside a loop

A `for` loop assigns too: at the start of each round it ties the loop name to the next item.

::: predict
This loop is meant to multiply every item of the list by 10. What does the program print? Follow the name `x`.

```python
nums = [1, 2, 3]
for x in nums:
    x = x * 10
print(nums)
```

Each round ties `x` to the next item of the list. `x = x * 10` then moves the name `x` to a new number. No line
reaches into the list, so the list is never changed. To change it, assign to a position, for example
`nums[i] = nums[i] * 10` inside `for i in range(len(nums)):`.
:::

The version that works assigns to positions of the list. `range(len(nums))` produces the positions 0, 1 and 2:

```python
nums = [1, 2, 3]
for i in range(len(nums)):
    nums[i] = nums[i] * 10    # change an object: position i of the list
print(nums)                   # [10, 20, 30]
```

::: note Coming from C, C++ or Java
In C and C++ a variable really is a box: `b = a` copies a struct or a `std::vector`, and you ask for sharing
with a pointer or a reference. Python is the other way round: every name behaves like a pointer that is followed
for you, `b = a` always shares, and you ask for a copy when you want one. Java programmers know this behaviour
from object references. In Python it holds for numbers too, because there are no primitive types. Arguments are
passed the way Java passes objects: the function gets the caller's object, not a copy, and assigning to the
parameter does not change what the caller's name is tied to.
:::

## Your turn

::: arrange
Build a program in which a function swaps the first and the last item of the caller's list. The function
returns nothing: it changes the object. (`nums[-1]` is the last item of a list.)

```python
def swap_ends(nums):
    first = nums[0]
    nums[0] = nums[-1]
    nums[-1] = first

data = [1, 2, 3, 4]
same = data
swap_ends(same)
print(data)
```
:::

::: exercise lrun01 complete
The loop is written for you. Fill in the two lines that act on the caller's lists. Before you type each one, say
which kind of line it is: does it move a name, or change an object?
:::

::: exercise lrun02 write
Now on your own. The function has to tell "equal" from "the same object", so decide first which comparison it
needs.
:::

::: explain
`a == b` is `True` for two lists. Why is that not enough to know what `print(a)` shows after `b.append(9)`? Say
what else you need to know, and what happens in each case.
---
`==` only says that the two lists have equal items at this moment. What matters for the `append` is whether `a`
and `b` are two names for one object (`a is b`) or two separate objects. If they are one object, the 9 shows
through `a` as well. If they are two objects, only the list that `b` is tied to grows, and `a` is unchanged.
:::

## How to recognise it

Stop and draw the names and the objects whenever one of these happens:

- A list "changes by itself". Look for a second name tied to the same object. Often it is the parameter of a
  function you called.
- A function "does nothing" to the list you gave it. Look for a line that moves its parameter, such as
  `nums = ...`, where it should change the object.
- A loop is meant to update a list and does not. Look for an assignment to the loop name.

You can skip the drawing for numbers and text. They cannot be changed in place, so two names for one number
never surprise you.

The next lesson, "Change it, or make a new one?", sorts the types and the list operations into those that change
an object and those that build a new one, and shows how to make a copy when you need one.
