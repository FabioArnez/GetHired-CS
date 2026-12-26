+++
id = "run2"
title = "Change it, or make a new one?"
minutes = 35
tier = "core"
requires = ["run1"]
leads_to = ["py03"]
summary = "Tell the operations that change a list in place from those that build a new one, and copy on purpose."
+++

**After this lesson you can** say for any list operation whether it changes the list in place or builds a new
one, and make a copy exactly where a program needs one.

## Start with a guess

Try this question before you read on. A wrong guess is fine: it shows you which rule is missing.

::: predict
Work out what this program prints.

```python
nums = [3, 1, 2]
result = nums.sort()
print(result, nums)
```

`nums.sort()` puts the items in order **in place**: it changes the one list object and builds no second list.
With nothing new to give back, it returns `None`. So `result` is `None`, and `nums` is sorted. If you expected
`[1, 2, 3] [3, 1, 2]`, you were thinking of `sorted(nums)`, which does the opposite on both counts: it builds a
new sorted list and leaves `nums` alone.
:::

## The question behind every operation

A short reminder of the picture this lesson builds on. A **name** is a label tied to an **object**. Assignment
ties a name to an object and never copies. Two names can be tied to one object, and then a change to the object
shows through both names.

That leaves one question to ask of every operation: does it **change** the object it works on, or does it
**make a new one**? In the guess above, mixing up the two gave a `None` where a list was expected. In other
programs it changes a list that somebody else was still using.

## Two families of types

Python's built-in types fall into two families:

| type | example | can the object be changed in place? |
|---|---|---|
| `int`, `float`, `bool` | `7`, `2.5`, `True` | no |
| `str` (text) | `"cat"` | no |
| `tuple` | `(1, 2)` | no |
| `list` | `[1, 2]` | **yes** |
| `dict`, `set` (taught in a later module) | `{"a": 1}`, `{1, 2}` | **yes** |

- A type whose objects can be changed in place is called **mutable**.
- A type whose objects can never change once they are built is called **immutable**. Every operation that
  seems to change such an object builds a new object.

A tuple is written with round brackets, and it behaves like a list that cannot be changed: you can read `t[0]`,
but `t[0] = 5` raises a `TypeError`. Text works the same way:

```python
word = "cat"
shout = word.upper()    # builds a new str; the object "cat" cannot change
print(word, shout)      # cat CAT
```

A classic slip is to write `word.upper()` on a line of its own and expect `word` to change. The new text is
built and thrown away at once.

::: quiz
What does this program print, and why?

```python
word = "cat"
other = word
word += "s"
print(other)
```

- [x] `cat`, because `word += "s"` moved the name `word` to a new object :: Yes. `"cat"` cannot change, so `+=` builds the new text `"cats"` and ties `word` to it. The name `other` is still tied to `"cat"`.
- [ ] `cats`, because `other` and `word` are two names for one object :: They were, until line 3. Text is immutable, so the object `"cat"` cannot have grown. What else can `word += "s"` have done?
- [ ] `cat`, because `other = word` made a copy of the text :: The output is right and the reason is wrong: no assignment copies. After line 2 there is one object `"cat"` with two names. Look at what line 3 does to the name `word`.
---
This is why sharing an immutable object is always safe: no name can change it behind the back of another name.
Every surprise with shared objects needs a mutable object with two names tied to it.
:::

## For a list, every job has two spellings

| the job | changes the list in place | builds a new list and leaves the old one alone |
|---|---|---|
| put in order | `a.sort()` | `sorted(a)` |
| reverse | `a.reverse()` | `a[::-1]` |
| add one item | `a.append(x)` | `a + [x]` |
| add several items | `a.extend(b)` | `a + b` |
| keep the first three items | `del a[3:]` | `a[:3]` |

`a[start:stop]` is a **slice**: a new list with the items from position `start` up to, but not including,
position `stop`. Leaving out `start` means "from the beginning", and leaving out `stop` means "to the end".
`a[::-1]` adds a step of -1, which walks the whole list backwards. `del a[3:]` goes the other way: it deletes
the items from position 3 onwards out of the list itself.

What they cost: an in-place spelling needs no second list, and `append` takes about one step however long the
list is. Every spelling in the right-hand column builds a whole new list, which takes one step per item and as
much extra memory as the new list has items. Sorting costs more than one pass over the list in either column.

Python has a convention for the methods in the left-hand column: **a method that changes its object in place
returns `None`**. That holds for `append`, `extend`, `insert`, `remove`, `sort`, `reverse` and `clear`. The one
exception you will use often is `pop`, which removes the last item in place and returns that item.

So this line destroys your only way to reach the list:

```python
nums = [3, 1, 2]
nums = nums.sort()      # the list is sorted, and then the name nums is moved to None
print(nums)             # None
```

When a `None` turns up where you expected a list, look for an in-place method whose result was assigned or
returned.

Now step through both columns of the table on one list. The name `same` stays tied to the first list for the
whole run, so it shows which lines changed that list and which built a new one.

::: trace
The view stops before lines 3, 4 and 5. Decide each time: does the line change the list that `same` is tied
to, or does it build a new list?

```python
a = [3, 1, 2]
same = a
b = sorted(a)  #? same
a.sort()  #? same
a = a + [4]  #? same
a.append(5)
print(a, same, b)
```

`sorted(a)` and `a + [4]` each built a new list and left the old one alone. `a.sort()` changed the old list in
place, and `same` showed it. After line 5 the name `a` is tied to the new list, so the `append` on line 6 did
not reach `same` either.
:::

## Choose the contract before you write the function

A function that works on a list can keep one of two promises. Decide which one, and say it aloud, before you
write the first line.

- **Change in place.** Work on the caller's object, with lines such as `nums[i] = ...`, `nums.append(...)` or
  `nums.sort()`. Return nothing.
- **Make a new one.** Build a new object, with `sorted(nums)`, `nums + [...]`, or a copy that you then change,
  and return it. The caller's object stays exactly as it was.

Problem statements name the contract. "Modify the list in place" asks for the first. "Return a new list" and
"do not modify the input" ask for the second. A function that does half of each, changing the caller's list and
also returning it as if it were new, is a common source of bugs.

::: predict
What does this print? Decide for each line whether it changes an object in place or makes a new one.

```python
a = [3, 1, 2]
b = sorted(a)
c = a
c.reverse()
print(a, b, c)
```

`sorted(a)` makes a new list, so `b` is tied to a separate object and no later line touches it. `c = a` copies
nothing: `c` becomes a second name for the list that `a` is tied to. `c.reverse()` changes that list in place,
so `a` and `c` both show `[2, 1, 3]`.
:::

::: note The odd one out: `+=` on a list
For a list, `a += [x]` changes the list in place, like `a.extend([x])`, so every other name tied to that list
sees the new item. `a = a + [x]` builds a new list and moves the name `a`, so other names see nothing. For
numbers, text and tuples both spellings build a new object, because those objects cannot change. When it
matters which of the two you get, write `a.append(x)` or `a = a + [x]`, and nobody has to remember this.
:::

## Copy on purpose

Assignment never copies. When you need a second, independent list, you have to ask for one. There are three
spellings, and they do the same thing: `list(a)`, `a[:]` and `a.copy()`.

```text
a ------> [1, 2, 3]
b ------> [1, 2, 3]          after  b = list(a):  equal lists, two objects
```

A copy of a list with n items takes n steps and n extra places in memory. That is the price of the "make a new
one" contract. In an interview you say it: "I copy first so that I do not modify the input, which costs extra
memory in proportion to the list."

Here is the contract in a function. `min(result)` is the smallest item, and `remove(v)` removes the first item
equal to `v`, in place. Run it. Then replace `list(nums)` by `nums` and run it again: the returned list is the
same, but `data` has lost its 1. That is the bug a missing copy causes.

```python run
def without_smallest(nums):
    result = list(nums)            # make a new one: a copy that belongs to this call
    result.remove(min(result))     # change in place, but only our own object
    return result

data = [4, 1, 3]
print(without_smallest(data))
print(data)
```

Changing an object in place is fine when the object is yours: one that the function built itself, and that
nobody else has a name for yet.

## A copy is only one level deep

Each position of a list is tied to an object, exactly as a name is. `list(a)`, `a[:]` and `a.copy()` build a new
outer list whose positions are tied to the **same** items. This is called a **shallow copy**. For a list of
numbers it is all you need, because numbers cannot change. For a list of lists, the inner lists are shared:

```python
grid = [[1, 2], [3, 4]]
twin = list(grid)        # a new outer list, tied to the same two rows
twin.append([5, 6])      # changes only twin's outer list
twin[0][0] = 99          # changes a row that both outer lists are tied to
print(grid)              # [[99, 2], [3, 4]]
print(twin)              # [[99, 2], [3, 4], [5, 6]]
```

```text
grid ---> [ . , . ]
            |   |
            v   v
       [99, 2] [3, 4]        two row objects, each reached from both outer lists
            ^   ^
            |   |
twin ---> [ . , . , . ]
                    |
                    v
                [5, 6]
```

To make the rows independent as well, copy every row:

```python
grid = [[1, 2], [3, 4]]
twin = [list(row) for row in grid]    # a new outer list of new rows
twin[0][0] = 99
print(grid)                           # [[1, 2], [3, 4]]
```

`[list(row) for row in grid]` is a **list comprehension**. It builds a new list by working out `list(row)` once
for every `row` in `grid`. It is short for a loop that appends to an empty list. For deeper nesting,
`copy.deepcopy(grid)` from the standard library copies every level. Both take one step for every item in every
row.

::: predict
What does this print? Draw the outer lists and the rows before you answer.

```python
rows = [[1], [2]]
backup = rows[:]
rows[0].append(7)
rows.append([3])
print(backup)
```

`rows[:]` is a shallow copy: a new outer list tied to the same two row objects. `rows[0].append(7)` changes a
row that both outer lists share, so `backup` shows the 7. `rows.append([3])` changes only the outer list of
`rows`, which `backup` does not share. The answer `[[1], [2]]` assumes the copy reached the rows, and
`[[1, 7], [2], [3]]` assumes nothing was copied at all.
:::

## The grid trap

`[0] * 3` builds the list `[0, 0, 0]`. Its three positions are tied to the same object `0`, which is harmless,
because the number 0 cannot change. One level up, the same operator is a trap. Run this and compare the three
lines of output:

```python run
bad = [[0] * 3] * 3                    # one row object, tied to three positions
bad[0][0] = 1
print(bad)

good = [[0] * 3 for _ in range(3)]     # [0] * 3 is worked out three times: three row objects
good[0][0] = 1
print(good)

print(bad[0] is bad[1], good[0] is good[1])
```

`[[0] * 3] * 3` builds one row first, and then an outer list whose three positions are all tied to that row.
The comprehension works out `[0] * 3` afresh in each of its three rounds, so every row is an object of its own.
The name `_` is an ordinary name; by convention it says "I do not use this value".

```text
bad ----> [ . , . , . ]              good ---> [ . , . , . ]
            |   |   |                            |   |   |
            +---+---+                            |   |   +---> [0, 0, 0]
                |                                |   +-------> [0, 0, 0]
                v                                +-----------> [1, 0, 0]
            [1, 0, 0]
```

Now step through the same trap on a grid of three rows and two columns. In the drawing, a row that is not an
object of its own is marked as the same list as an earlier row.

::: trace hide=_
Watch row 2 of each grid. No line of the program writes to `bad[2]` or `good[2]`, yet the view asks three times
what that row will hold.

```python
bad = [[0] * 2] * 3
bad[0][0] = 1  #? bad[2]
bad[1][1] = 5  #? bad[2]
good = []
for _ in range(3):
    good.append([0] * 2)
good[0][0] = 1  #? good[2]
good[1][1] = 5
print(bad)
print(good)
```

The three positions of `bad` are tied to one row, so a change made through any of them shows in all three. The
loop worked out `[0] * 2` three times, which gave `good` three rows of its own. That loop does the same job as
the comprehension `[[0] * 2 for _ in range(3)]`.
:::

::: quiz
You need a grid of 2 rows and 3 columns filled with zeros, and later you will set single cells, for example
`grid[1][2] = 5`. Which line builds a grid in which that changes one cell only?

- [ ] `grid = [[0] * 3] * 2` :: `[0] * 3` is worked out once, so there is one row object, and the outer `* 2` ties both positions to it. Count how many rows a change to that object would show in.
- [ ] `grid = [[0, 0, 0]] * 2` :: Writing the row out in full changes nothing. The outer `* 2` still repeats a tie to the one row object.
- [ ] `grid = [[0 for _ in range(3)]] * 2` :: The inner comprehension builds one row. The outer `* 2` then repeats a tie to that single row, so both positions share it.
- [x] `grid = [[0] * 3 for _ in range(2)]` :: Yes. The comprehension works out `[0] * 3` once per round, so the two rows are two objects. The inner `* 3` is safe because it repeats the number 0, which cannot change.
:::

## The default that is built only once

A parameter can have a **default value**, which is used when the caller leaves that argument out, as in
`def greet(name, greeting="Hello"):`. Python builds the default object **once**, when it runs the `def` line,
and not once per call. With an immutable default, such as a number, text or `None`, you never notice. A mutable
default is one object shared by every call that uses it.

::: predict
What do the two `print` lines show?

```python
def add_item(item, basket=[]):
    basket.append(item)
    return basket

print(add_item("a"))
print(add_item("b"))
```

The list `[]` in the `def` line is built once, when the function is defined. Both calls leave out `basket`, so
both use that one list, and the second call finds `"a"` still in it. If you answered `['b']` for the second
line, you assumed a fresh `[]` for each call.
:::

The standard repair uses `None` as the default and builds the list inside the body, which runs on every call:

```python
def add_item(item, basket=None):
    if basket is None:
        basket = []          # a new list in every call that needs one
    basket.append(item)
    return basket
```

`None` is immutable, so sharing it between calls is safe. Interviewers like to ask about this trap, and they
expect this repair.

::: note Coming from Java or C++
Java's `String` is immutable in the same way as Python's `str`. In C++, `b = a` copies a `std::vector` with all
its items, and `std::vector<std::vector<int>> grid(3, std::vector<int>(3))` gives three independent rows; in
Python, `b = a` shares the list and `[[0] * 3] * 3` shares the row. Python's shallow copy matches Java's
`new ArrayList<>(a)`: a new outer list that refers to the same items.
:::

## Your turn

::: arrange
Build a function that returns an `n` by `n` grid with 1 on and below the diagonal and 0 above it. The rows must
be separate objects, or the loops would fill every row completely.

```python
def staircase(n):
    grid = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(r + 1):
            grid[r][c] = 1
    return grid

print(staircase(3))
```
:::

::: exercise lrun03 complete
One job under both contracts. Each function has one gap. Before you fill it, say whether the list you are about
to touch belongs to the caller or to you.
:::

::: exercise lrun04 write
Now on your own. The function keeps changing one list and has to remember what it looked like at every step.
:::

::: explain
`[0] * 3` and `[[0] * 3] * 3` both build a list whose positions all refer to one and the same object. Why is the
first harmless and the second a trap?
---
In `row = [0] * 3` the repeated object is the number 0, which is immutable. `row[1] = 5` ties that one position
to another object and leaves the other positions alone. In `grid = [[0] * 3] * 3` the repeated object is a list,
which is mutable. `grid[0][1] = 5` changes that one row object, and all three positions of the outer list are
tied to it, so the change shows in every row. Sharing only hurts when the shared object can be changed in place.
:::

## How to recognise it

In a problem statement, look for the contract:

- "in place", "modify the input", "without extra memory": change the caller's object and return nothing.
- "return a new list", "do not modify the input": build a new object, and copy before you change anything.

In a program that misbehaves, these signs point at this lesson:

- A `None` where a list should be: the result of an in-place method was assigned or returned.
- Rows that change together: one row object is tied to several positions.
- A "backup" that changes with the original: it was never copied, or it is a shallow copy of a nested list.
- Items from an earlier call that turn up in a later one: a mutable default value.

None of this applies to numbers and text, or to tuples that hold only numbers and text. Nobody can change them
behind your back, so they never need a copy, and copying them is wasted work. (A list stored inside a tuple is
still a list: it can be changed, even though the tuple around it cannot.)

Next, in the gym: py03 asks for functions that take a nested list apart and hand its items back in a new form.
None of them may change the caller's list, and one of them asks for a shallow copy by name.
