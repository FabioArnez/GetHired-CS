+++
id = "lab1"
title = "Lab: build a dynamic array"
minutes = 55
kind = "lab"
tier = "core"
requires = ["pyds1", "cost2"]
leads_to = []
summary = "Write your first class: a growable array on a fixed block of slots, and see in your own code why append is cheap."
+++

**After this lab you can** write a small class that keeps its own data, and explain from code you wrote why
`append` on a list is cheap, why `insert(0, x)` is not, and why a full list moves to a block twice as large.

## What you will build, and why

The lesson on lists (pyds1) said that a Python list is a **dynamic array**: one block of numbered slots, with a
few spare slots at the end. The lesson on space and trade-offs (cost2) said that a full list moves to a larger
block, and that this is why `append` is "amortised O(1)". You took both on trust.

In this lab you build that structure yourself, in six steps, from the one thing that a computer's memory
really offers: a block with a fixed number of slots. Your class is called `DynamicArray`. When it is finished,
every line of the cost table for lists describes a loop that you wrote, so you no longer have to remember the
table. You can work it out.

A lab is not like the lessons so far. It shows no finished code, because the code is the exercise. You get the
design, the rules that the structure must keep at all times, a drawing on which you try the hard operation by
hand, and tests for every step.

This is how the finished class is used:

```text
a = DynamicArray()         an empty array on a block of 4 slots
a.append(7)
a.append(3)
a.append(9)
len(a)             ->  3
a.get(1)           ->  3
a.set(1, 8)                the array now holds 7, 8, 9
a.insert(0, 5)             5, 7, 8, 9: the block of 4 slots is full
a.append(6)                the values move to a block of 8 slots: 5, 7, 8, 9, 6
a.capacity()       ->  8
a.delete(1)        ->  7   5, 8, 9, 6
a.pop()            ->  6   5, 8, 9
```

## A class in five minutes

`DynamicArray` is a class, and this course has not asked you to write one before. Until now your programs were
functions that received their data as arguments. An array has data that must stay together from one call to the
next: the block, and how much of it is in use. A **class** bundles such data with the functions that work on it.

You have used classes all along. `list` is one, `[1, 2]` is an object of that class, and `nums.append(3)` calls
a function that belongs to it. Here is a small class of your own, a tally counter. Run it.

```python run
class Tally:
    def __init__(self):             # runs once on every new object
        self.count = 0              # a field: data that belongs to this one object
        self.last = None

    def add(self, label):           # a method: its first parameter is the object itself
        self.count += 1
        self.last = label

    def undo(self):
        if self.count == 0:
            raise IndexError("nothing to undo")    # refuse: stop here and report an error
        self.count -= 1

    def __len__(self):              # Python calls this for len(t)
        return self.count


t = Tally()                         # make an object; Python runs __init__ on it
t.add("bus")                        # runs add with self = t and label = "bus"
t.add("tram")
print(len(t), t.count, t.last)

u = Tally()                         # a second object, with fields of its own
print(len(u), len(t))
try:
    u.undo()
except IndexError as err:
    print("refused:", err)
```

Five things to take from it:

- **`class Tally:`** starts the recipe. Calling the class, `Tally()`, makes a new object from it.
- **`__init__`** runs once on each new object and sets up its **fields**: names that live inside the object,
  written `self.count`. A field is a name tied to an object, as in the lesson on names and objects (run1). Two
  objects of one class have separate fields: adding to `t` did nothing to `u`.
- **A method** is a function defined inside the class. Its first parameter is the object it was called on, and
  everyone names that parameter `self`. You do not pass it yourself: `t.add("bus")` runs `add` with `self` tied
  to `t`. Inside a method, the object's fields and its other methods are reached through `self`.
- **Names with two underscores on each side** are methods that Python calls for you. `Tally()` calls
  `__init__`, and `len(t)` calls `__len__`. That is how an object of your own class can answer `len`.
- **`raise IndexError("...")`** is how a method refuses. It stops at once and the caller gets an error, as
  happens with `[].pop()`. A method that cannot do its job must raise, not return a value it made up.

Now change the program: add a method `reset(self)` that sets `self.count` back to 0, call `t.reset()` before
the first `print`, and run it again. That is all of classes that the labs use, and the later labs point back to
this section.

## The design: a block and a count

Your class may use one building block: a list made with `[None] * capacity`, treated as a row of slots that
cannot grow. You may read a slot, `block[i]`, and write a slot, `block[i] = x`. Everything else that a Python
list can do (`append`, `insert`, `pop`, slices, `+`, `del`) is off limits on the block, because those are the
operations you are about to build.

A `DynamicArray` has two fields: the block, and the number of slots in use, called `size` in the drawings.

```text
a DynamicArray that holds 7, 3, 9               size = 3, capacity = 4

index:       0      1      2      3
          +------+------+------+------+
block:    |  7   |  3   |  9   | None |
          +------+------+------+------+
           \______ in use ______/  spare
```

The **capacity** is the number of slots in the block. The **length** is the number of values, and that is what
`len(a)` reports: 3 here. The spare slot is the array's own business. No caller ever sees it.

### Three rules that every method keeps

An **invariant** is a statement about the fields that is true before every method call and true again after
it. A method may break it for a moment in the middle. Invariants are what you check your code against: after
each method you write, ask whether all three still hold.

1. **The values are packed at the front.** They sit in slots 0 to `size - 1`, in order, with no gap.
2. **The rest is spare.** The slots from `size` on hold `None`, and no method hands out what is in them.
3. **`size` is never larger than the capacity**, and the capacity changes in one way only: it doubles.

Much of the class follows from these rules:

- Rule 1 says where the next free slot is: always slot `size`. That is where `append` writes, and it is why
  `append` moves nothing.
- Rule 2 says which indices are valid: 0 to `size - 1`, and no others. Python will not enforce this for you.
  In the drawing, `block[3]` exists, so reading it is not an error, and `block[-1]` is Python's way of saying
  "the last slot", which is that same spare slot. Your methods must compare the index with `size` themselves
  and raise `IndexError`. Your array does not support negative indices: it refuses them.
- Rule 2 also says what `pop` owes: the slot it empties must be spare again afterwards.

## When the block is full: move to a block twice as large

A block cannot grow. So an `append` that finds the block full moves house first:

```text
append(6) when size = 4 and capacity = 4

old block:   |  5  |  7  |  8  |  9  |
                |     |     |     |         1. make a new block with twice as many slots
                v     v     v     v         2. copy every value to the same index of the new block
new block:   |  5  |  7  |  8  |  9  |     |     |     |     |
                                            3. from now on the array uses the new block
                                            4. there is room again: the ordinary append goes ahead

afterwards:  |  5  |  7  |  8  |  9  |  6  |     |     |     |        size = 5, capacity = 8
```

Part 3 is one assignment to the field that holds the block. Nothing refers to the old block after that, and
Python frees it. The copy in part 2 costs one step per value, O(n), for that one `append`. How often it happens
is the subject of the questions at the end.

## Shifting: the direction matters

`insert(i, x)` has to free slot `i`, so every value from index `i` on moves one slot to the right. `delete(i)`
leaves a gap at slot `i`, so every value after it moves one slot to the left. A value moves by being copied
into the neighbouring slot, and a copy overwrites what that slot held. So the copies must happen in the right
order. Do both by hand before you write them.

::: hand show=slots
`insert(1, 5)` on an array that holds 7, 3, 9, 4 in a block of 6 slots. Slot 1, which holds the 3, has to be
freed for the 5, so the values 3, 9 and 4 must each move one slot to the right. A move copies the value into the slot on its right and overwrites what
was there. Click the cells in the order in which their values have to move so that no value is lost: with each
click, that value is copied one slot to the right. When the last of the three has moved, the gym writes the 5
into slot 1: then press Done.

```python
slots = [7, 3, 9, 4, None, None]
size = 4
i = 1
j = size
while j > i:
    slots[j] = slots[j - 1]  #! pick slots[j - 1]
    j -= 1
slots[i] = 5
size += 1
```

You started at the far end: the 4 could move because the slot on its right was spare, then the 9 could move
into the slot that the 4 had left, then the 3. Starting with the 3 would have overwritten the 9 before it had
moved, and every slot after index 1 would have ended up holding a 3.
:::

::: hand show=slots
`delete(1)` on an array that holds 7, 3, 9, 4, 8 in a block of 6 slots. The 3 goes, and the values 9, 4 and 8
must each move one slot to the left to close the gap. A move copies the value into the slot on its left and
overwrites what was there. Click the cells in the order in which their values have to move so that no value
that is still needed is lost: with each click, that value is copied one slot to the left. When the last of the
three has moved, the gym clears the slot at the end, which is spare again: then press Done.

```python
slots = [7, 3, 9, 4, 8, None]
size = 5
i = 1
removed = slots[i]
for j in range(i, size - 1):
    slots[j] = slots[j + 1]  #! pick slots[j + 1]
size -= 1
slots[size] = None
```

This time you started next to the gap: the 9 could overwrite the 3, which was going anyway, then the 4 could
overwrite the old 9, then the 8. The two operations run in opposite directions. An insert starts at the far
end, where the spare slot is. A delete starts beside the slot that is being given up.
:::

An insert at index `i` moves `size - i` values, and a delete moves the `size - i - 1` values after the one
that goes: nearly everything when `i` is 0, nothing at the end.

## Build it

::: exercise llab01 build
Open the file and read its docstring: it states every method, what it returns and which errors it must raise.
Then work through the six steps in order, and run the tests after each one. The tests of a step use only the
methods of that step and of the steps before it, so step 1 turns green while the others are still red.
:::

## What it costs, and why it is built this way

::: predict
`copies` models an array that starts on a block of 4 slots. Each time an append finds the block full, every
value is copied into a new block: with `doubling` the new block is twice as large, without it the new block has
4 slots more. The function counts the values copied during the given number of appends. What does this print?

```python
def copies(appends, doubling):
    capacity, length, moved = 4, 0, 0
    for _ in range(appends):
        if length == capacity:              # full: every value moves to a new block
            moved += length
            if doubling:
                capacity = 2 * capacity
            else:
                capacity = capacity + 4
        length += 1
    return moved

print(copies(32, True), copies(32, False))
```

With doubling the block is full at lengths 4, 8 and 16, so 4 + 8 + 16 = 28 values are copied. With 4 more slots
each time it is full at 4, 8, 12, 16, 20, 24 and 28, and those add up to 112. The gap widens fast: for 320
appends the two counts are 508 and 12 640. With doubling the copies stay below twice the number of appends,
however many there are. With a fixed step they grow like the square of it.
:::

::: quiz
A dynamic array keeps n values packed at the front of a block that still has spare slots at the end. What does
`insert(0, x)` cost, and why?

- [ ] O(1): there are spare slots, so nothing has to be copied :: The spare slots are at the end of the block, and the new value has to go into slot 0, which is taken. What must happen to the value that is there, and to the one after it?
- [x] O(n): each of the n values moves one slot to the right :: Right. Slot 0 is only free once every value has moved, last one first. Spare room saves the move to a new block, not the shift. At the other end, `insert(n, x)` moves nothing.
- [ ] O(1) amortised, as for `append`: the expensive calls are rare :: Averaging helps `append` because only a few appends copy anything. Here every single call moves all n values, so there is nothing cheap to average with.
- [ ] O(n), but only when the block is full and has to grow :: Growing is one O(n) cost, and it is rare. Look for the cost that is paid on every call, even with spare slots.
:::

::: predict
A dynamic array keeps its values in a block, which is a Python list with some spare slots at the end. Here the
block has 4 slots and 3 of them are in use. What do these three reads of the block give?

```python
block = [7, 3, 9, None]
size = 3
for i in (2, 3, -1):
    print(i, block[i])
```

Index 2 is the last value. Index 3 is a spare slot, and index -1 means "the last slot of the list", which is
that spare slot again. Python raises nothing in either case, because for Python the block has four items. So an
array built on a block must compare every index with `size` itself and raise `IndexError`. Otherwise it hands
out `None` for a value that was never stored, and the caller cannot tell that from a stored `None`.
:::

::: explain
A dynamic array that is full moves to a block **twice** as large. Moving to a block with a fixed number of
extra slots, say 4 more, would waste less memory. Why is doubling the right choice all the same? Compare the
number of copies that n appends cause in each case.
---
With doubling, the blocks that are copied hold 4, 8, 16, ... values, and for n appends those sizes add up to
less than 2n. So n appends cost O(n) together, which is O(1) for each one on average: amortised O(1). With 4
extra slots, a copy happens every 4 appends and copies everything stored so far: 4 + 8 + 12 + ... is about
n²/8, which is O(n²) together and O(n) for each append on average. The price of doubling is memory: straight
after a move, half of the block is spare.
:::

## Python's own list

Your array doubles. Python's list also grows in proportion to its length, but by a smaller step. This program
works out the capacity of a real list from its size in bytes (8 bytes per slot) and prints a line each time the
capacity changes. Run it, and compare the numbers with the `capacity()` of your own class.

```python run
import sys

nums = []
empty = sys.getsizeof(nums)             # the size of a list with no slots
shown = None
for x in range(70):
    capacity = (sys.getsizeof(nums) - empty) // 8
    if capacity != shown:
        print(f"length {len(nums):2}: capacity {capacity}")
        shown = capacity
    nums.append(x)
```

::: note What Python's list does differently
It grows by about an eighth of its length, not by doubling. That copies more often and wastes less memory, and
because the step is still a fixed share of the length, `append` stays amortised O(1). It also shrinks: when a
list falls below half of its block, the block is made smaller. It accepts negative indices by adding the length
to them, which your array refuses. And its shifts are done by one fast memory move, so `insert(0, x)` on a list
is O(n) with a small constant. It is still O(n).
:::

## What you have now

You wrote the structure behind every Python list. When an interviewer asks why `append` is O(1) or what
`insert(0, x)` costs, you can answer from the loops you wrote, not from a table.

The next lab, "Lab: build a hash map", builds a `dict` of your own on the same footing. It assumes that you can
write a class with `__init__`, a few methods and `__len__`, as you did here.
