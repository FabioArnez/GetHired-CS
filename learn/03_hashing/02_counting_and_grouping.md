+++
id = "hash2"
title = "Counting and grouping"
minutes = 40
tier = "core"
requires = ["hash1"]
leads_to = ["alg03", "alg04", "alg05"]
summary = "Keep a count per value, or a list of items per computed key, and answer many questions after one pass."
+++

**After this lesson you can** count every value of a list in one pass with a dict, say which questions that
count answers, and collect items into groups under a key that you compute from each item.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this function and work out what it prints.

```python
def most_common(nums):
    best, best_count = None, 0
    for x in nums:
        count = 0
        for y in nums:
            if y == x:
                count += 1
        if count > best_count:
            best, best_count = x, count
    return best, best_count

print(most_common([5, 2, 5, 9, 2, 5]))
```

For each value `x`, the inner loop walks the whole list and counts the copies of `x`. The value 5 has three
copies, more than any other value, so the function returns 5 together with its count. Two values after `return`,
separated by a comma, make a tuple, which is why the output has round brackets.
:::

## The slow way, and why it is slow

That function is correct. Its cost is the problem. For every one of the n values it re-reads all n values:

| n | comparisons |
|---|---|
| 1 000 | 1 000 000 |
| 100 000 | 10 000 000 000 |

Look at what the inner loop is for. It asks one question, again and again: **how many times does this value
occur?** In the last lesson the memory was a set, and it answered "have I seen this value?" with yes or no. Here
the answer is a number. So the memory must hold a number for each value: a dict that maps each value to its
count. Such a dict is called a **frequency map**, or a count for short.

Run both versions. The fast one uses the idea of this lesson; the next section explains it line by line. Then
change `* 3` to `* 6`, which doubles the length of the list, and run again: the slow one takes about four times
as long, the fast one about twice.

```python run
import time

def most_common_slow(nums):
    best, best_count = None, 0
    for x in nums:
        count = 0
        for y in nums:
            if y == x:
                count += 1
        if count > best_count:
            best, best_count = x, count
    return best, best_count

def most_common_fast(nums):
    counts = {}
    for x in nums:                           # one pass to count
        counts[x] = counts.get(x, 0) + 1
    best, best_count = None, 0
    for x, count in counts.items():          # one pass over the counts
        if count > best_count:
            best, best_count = x, count
    return best, best_count

nums = list(range(500)) * 3  # 1500 values: 0 to 499, three times over
for f in (most_common_slow, most_common_fast):
    start = time.perf_counter()
    f(nums)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.2f} ms")
```

## Counting: the memory holds a number

The last lesson built every solution from four parts: create the memory, walk the input once, ask the memory
first, then remember the current value. All four are still here. Only the answer to *what must I remember?* has
changed: not that a value was seen, but how many times.

1. **Create the memory.** An empty dict that will map each value to the number of times you have passed it.
2. **Walk the input once.** One loop, left to right.
3. **Ask the memory first.** How many times have I passed `x` already? `counts.get(x, 0)` answers that, and it
   answers 0 for a value that is not in the dict yet. (`d.get(key, default)` returns the default for a missing
   key, where `d[key]` would raise `KeyError`.)
4. **Then remember the current value.** Store that number plus one.

```python
def count_values(nums):
    counts = {}                      # 1. create the memory: value -> count
    for x in nums:                   # 2. walk the input once
        before = counts.get(x, 0)    # 3. ask the memory first
        counts[x] = before + 1       # 4. then remember the current value
    return counts
```

Parts 3 and 4 are usually written as one line: `counts[x] = counts.get(x, 0) + 1`.

Here is the loop on `[5, 2, 5, 9, 2, 5]`, one row per round:

| `x` | `counts.get(x, 0)` | `counts` afterwards |
|---|---|---|
| 5 | 0 | {5: 1} |
| 2 | 0 | {5: 1, 2: 1} |
| 5 | 1 | {5: 2, 2: 1} |
| 9 | 0 | {5: 2, 2: 1, 9: 1} |
| 2 | 1 | {5: 2, 2: 2, 9: 1} |
| 5 | 2 | {5: 3, 2: 2, 9: 1} |

Now step through the same function on another list. The view asks three times what the dict will hold once
line 5 has stored the new count.

::: trace
Each round does one of two things to `counts`: it adds a new key with the count 1, or it raises the count
that an old key already has. Decide which, before line 5 runs.

```python
def count_values(nums):
    counts = {}
    for x in nums:
        before = counts.get(x, 0)
        counts[x] = before + 1  #? counts
    return counts

print(count_values([8, 8, 3, 8, 5, 3]))
```

Six values went in, and the dict ended with three keys: one for each distinct value, in the order in which the
values first appeared. A repeated value never added a key. It only raised a count.
:::

::: quiz
This function is meant to count how often each value occurs. What happens when it runs on `[5, 2, 5]`?

```python
def count_values(nums):
    counts = {}
    for x in nums:
        counts[x] += 1
    return counts
```

- [ ] It returns `{5: 2, 2: 1}` :: `counts[x] += 1` has to read `counts[x]` before it can add to it. Trace the first round: is there a 5 in the empty dict to read?
- [x] It raises `KeyError` :: Right, and on the very first value. `counts[x] += 1` means `counts[x] = counts[x] + 1`, and reading a key that a plain dict does not have raises `KeyError`. Writing `counts.get(x, 0) + 1` supplies the missing 0.
- [ ] It returns `{5: 1, 2: 1}` :: Nothing is stored at all. The line stops while it reads the old count, before it can write a new one.
- [ ] It returns `{}` :: The loop body does run for the first value. It fails there; it is not passed over.
:::

::: predict
Trace this on paper: write the dict down after every round, then work out the list that is printed.

```python
def earlier_copies(nums):
    counts = {}
    out = []
    for x in nums:
        out.append(counts.get(x, 0))
        counts[x] = counts.get(x, 0) + 1
    return out

print(earlier_copies([7, 3, 7, 7, 3]))
```

The count is read before it is raised, so each value is told how many copies of it came **earlier**: none for
the first 7 and the first 3, then one and two for the later 7s, and one for the second 3. With the two lines of
the loop body swapped, every number would be one higher, because each value would count itself.
:::

## `Counter` does the same in one call

Python has this loop built in. `Counter`, from the `collections` module, takes a list (or a string, or anything
else you can loop over) and returns its frequency map. A `Counter` is a dict with two conveniences: you build it
in one call, and reading a missing key gives 0 instead of raising `KeyError`.

```python
from collections import Counter

nums = [5, 2, 5, 9, 2, 5]

by_hand = {}
for x in nums:
    by_hand[x] = by_hand.get(x, 0) + 1

counts = Counter(nums)
print(by_hand)
print(counts)
print(counts == by_hand)       # the same keys with the same counts
print(counts[9], counts[4])    # 4 is not in nums: a Counter answers 0
```

```text
{5: 3, 2: 2, 9: 1}
Counter({5: 3, 2: 2, 9: 1})
True
1 0
```

In an interview, write `Counter(nums)`. Keep the hand-written line ready as well, for the problems where
something else has to happen in the same pass, as in `earlier_copies` above.

## What a count can answer

Building the count is one pass, O(n). Afterwards it answers a whole family of questions:

| question | how | cost, once the count exists |
|---|---|---|
| how many times does `x` occur? | `counts.get(x, 0)` | one step |
| which value occurs most often? | `max(counts, key=counts.get)` | one walk over the dict |
| which values occur exactly once? | `[x for x in counts if counts[x] == 1]` | one walk over the dict |
| do lists `a` and `b` hold the same items, in any order? | `Counter(a) == Counter(b)` | one walk over the dict |

Only the first row is a single step. The other three walk the dict once, and a dict of counts has at most n
keys, so the whole job is still O(n). The function at the top of this lesson needed O(n²) for the second row
alone.

In the second row, `max` goes through the keys of the dict, and `key=counts.get` tells it to compare the keys
by their counts instead of by their own size. The third row is a list comprehension: it builds the list of the
keys `x` that pass the test after `if`.

The last row works because two lists hold the same items exactly when every value has the same count in both.
A set cannot decide that, because a set forgets how many.

::: predict
Three lists. What does this print?

```python
from collections import Counter

a = [3, 1, 3, 2]
b = [2, 3, 1, 3]
c = [1, 2, 3]

print(Counter(a) == Counter(b), Counter(a) == Counter(c), set(a) == set(c))
```

`a` and `b` hold the same values the same number of times, in a different order, so their counts are equal. `c`
has only one 3, so its count differs from the count of `a`. The two sets are equal all the same: a set records
that 3 is present and forgets how often. When "how many" matters, compare counts, not sets.
:::

A count also forgets where the values stood. When a question is about order, such as *the first value that
occurs exactly once*, count in one pass and then walk the **input** a second time, looking each value up. Two
passes of n steps are still O(n).

### What counting costs

- **Time:** one pass, and each round is one lookup and one store, each O(1) on average. Total **O(n)**.
- **Space:** one entry for each distinct value. That is **O(n)** at worst, when all the values differ, and far
  less when values repeat a lot.

In an interview: "counting with nested loops is O(n²) time and O(1) space; with a dict of counts it is O(n)
time and O(n) space".

## Grouping: the memory holds a list for each key

A count keeps a number for each value. Sometimes you need the items themselves, split into piles: the words
that start with the same letter, the points in the same row. Then the memory maps a **key** to the list of
items that share it.

The key is usually not the item itself. It is something you **compute from the item**: its first letter, its
row, its length.

A worked example. *Group a list of words by their first letter.*

The slow way keeps a list of piles and, for each word, searches the piles for the one it belongs to. That is
the inner search of the last lesson again, and the cure is the same: let a dict find the pile in one step.

1. **Create the memory.** `defaultdict(list)`, from the `collections` module: a dict that puts an empty list in
   place the first time a key is used, so you can append without checking whether the key is there.
2. **Walk the input once.**
3. **Ask the memory first.** Which list does this item belong to? To ask, compute the item's key; `groups[key]`
   is its list.
4. **Then remember the current item.** Append it to that list.

```python
from collections import defaultdict

def by_first_letter(words):
    groups = defaultdict(list)    # 1. create the memory: key -> list of items
    for w in words:               # 2. walk the input once
        key = w[0]                #    compute the key from this item alone
        groups[key].append(w)     # 3. ask for the key's list, 4. remember the item in it
    return groups
```

Here is the loop on `["cat", "bee", "cow", "ant", "bat"]`:

| `w` | key | `groups` afterwards |
|---|---|---|
| "cat" | "c" | {"c": ["cat"]} |
| "bee" | "b" | {"c": ["cat"], "b": ["bee"]} |
| "cow" | "c" | {"c": ["cat", "cow"], "b": ["bee"]} |
| "ant" | "a" | {"c": ["cat", "cow"], "b": ["bee"], "a": ["ant"]} |
| "bat" | "b" | {"c": ["cat", "cow"], "b": ["bee", "bat"], "a": ["ant"]} |

Now step through the same loop with another key: the remainder that a number leaves when it is divided by 3.
The view asks three times what the list of the current key will hold after the append.

::: trace
Watch what `groups[key]` does on line 7. For a key that is new, the `defaultdict` first puts an empty list in
place. For a key that it has met before, it hands back the list that is already there.

```python
from collections import defaultdict

def by_remainder(nums):
    groups = defaultdict(list)
    for x in nums:
        key = x % 3
        groups[key].append(x)  #? groups[key]
    return groups

print(dict(by_remainder([7, 5, 10, 3, 8])))
```

Three different remainders gave three lists. Inside each list the numbers stand in the order in which they
arrived, 7 before 10 and 5 before 8: grouping does not sort. No line of the program asked whether a key was
already in the dict.
:::

::: predict
Each point is a `(row, col)` pair. Keep the dict on paper and work out the three things this prints.

```python
from collections import defaultdict

points = [(0, 2), (1, 0), (0, 5), (2, 2), (1, 3), (0, 0)]
cols_in_row = defaultdict(list)
for r, c in points:
    cols_in_row[r].append(c)

print(len(cols_in_row), cols_in_row[0], cols_in_row[2])
```

The key is the row, and the points lie in three different rows, so the dict has three entries. Row 0 collects
2, 5 and 0 in the order in which they arrived: grouping does not sort. Row 2 has a single point, so its list
has one item.
:::

## Choosing the key is the real work

The loop is the same for every grouping problem. What changes is one line: the key. Find it by asking **what do
all members of a group have in common, and can I compute it from one item alone?**

This is the last lesson's question *what completes an answer?* in a new form. For the item in your hand, the
answer is completed by the other items with the same key, and the dict hands you their list in one step.

| group together | what the members share | key for one item |
|---|---|---|
| words with the same first letter | the first letter | `w[0]` |
| words with the same length **and** the same first letter | both | `(len(w), w[0])` |
| integers that leave the same remainder when divided by 3 | the remainder | `x % 3` |
| points `(row, col)` in the same row | the row | `p[0]` |

A key must pass two tests.

- **Equal inside a group, different between groups.** For the second row of the table, `len(w)` alone fails:
  it puts "cat" and "bee" in one group, although their first letters differ.
- **Hashable.** A dict finds a key by computing a number from it, its hash, and that only works for values that
  cannot change: numbers, strings, and tuples of those. A list can change, so Python refuses it as a key with a
  `TypeError` that says `unhashable type: 'list'`. When a key has several parts, make it a tuple, as in
  `(len(w), w[0])`. When what you computed is a list, convert it with `tuple(...)`.

Run this, then change the key and run again. Try `w[0]`, `len(w)` and `w[-1]` (the last letter). Then try the
list `[len(w), w[0]]` and read the error.

```python run
from collections import defaultdict

words = ["cat", "bee", "cow", "crow", "ant", "bear", "cod"]

groups = defaultdict(list)
for w in words:
    key = (len(w), w[0])       # the one line that changes from problem to problem
    groups[key].append(w)

for key, members in groups.items():
    print(key, members)
```

::: quiz
Times are stored as minutes since midnight, for example `[65, 130, 70, 615, 125]`. You want to group the times
that fall in the same clock hour, so 65 and 70 (both between 1:00 and 2:00) belong together. Which key do you
compute for a time `t`?

- [ ] `t % 60` :: That is the minute within the hour. 65 and 125 would both get the key 5 and land in one group, although they are an hour apart.
- [ ] `[t // 60, t % 60]` :: Two things go wrong. A list cannot be a dict key at all (`TypeError`: unhashable type), and with the minute in the key only identical times would share a group.
- [ ] `t` itself :: Then two times share a key only when they are equal. That collects duplicates; it does not group by hour.
- [x] `t // 60` :: Yes. All times in one hour have the same number of whole hours since midnight, and times in different hours do not.
:::

### What grouping costs

- **Time:** one pass, and each round computes one key and does one lookup and one append. With a key that
  takes O(1) to compute, that is **O(n)** in total. A key that takes L steps, such as a tuple built from the L
  letters of a word, makes it O(n × L). Say the cost of the key aloud, because interviewers ask.
- **Space:** every item is stored once, plus one key for each group: **O(n)**.

::: note Coming from Java or C++
In C++, `counts[x]++` works on an `unordered_map`, because `operator[]` inserts a zero for a missing key. A
Python dict raises `KeyError` instead: write `counts.get(x, 0) + 1`, or use `Counter` or `defaultdict(int)`,
which start a missing key at 0. Java's `map.merge(x, 1, Integer::sum)` is the counting line, and
`map.computeIfAbsent(key, k -> new ArrayList<>()).add(item)` is what `defaultdict(list)` does for you.
:::

::: note A defaultdict creates keys when you read them
Reading `groups[key]` for a key that is not there puts an empty list into the dict, so a careless lookup makes
the dict grow. To test whether a group exists, write `key in groups`, which creates nothing. A `Counter` is
different: reading a missing key gives 0 and stores nothing.
:::

## Your turn

::: arrange
Build a function that returns the first value that occurs exactly once in the list, or `None` if every value
repeats. It counts in one pass, then walks the input a second time.

```python
def first_single(nums):
    counts = {}
    for x in nums:
        counts[x] = counts.get(x, 0) + 1
    for y in nums:
        if counts[y] == 1:
            return y
    return None

print(first_single([4, 6, 4, 9, 6, 2]))
```
:::

::: exercise lhash03 complete
The pass is written for you. Fill in the two missing parts: what to ask the count, and how to update it.
:::

::: exercise lhash04 write
Now a grouping on your own. The loop is the one you know; the work is to find the key. Ask what all the points
on one diagonal have in common.
:::

::: explain
You have to split n items into groups. A colleague keeps a plain list of groups and, for each new item, compares
it with one member of every group until the right group is found. Why is a dict keyed by something computed
from the item faster, and what must be true of that key?
---
The colleague's version searches the groups for every item, so it costs up to n × g steps for g groups, which
is O(n²) when most items are alone in their group. A key computed from the item alone turns that search into
one dict lookup, so each item costs O(1) plus the cost of computing its key. The key must be equal for all
members of a group and different for items of different groups, and it must be hashable: a number, a string or
a tuple, not a list.
:::

## How to recognise it

Reach for a **count** when a problem says "how many times", "most frequent", "appears exactly once" or "more
than half", or when it asks whether two collections hold the same items in a different order. Reach for
**grouping** when it says "group" or "collect all the ... that share ...", or when items count as the same
under some rule and you can turn that rule into a key.

Neither applies when belonging together cannot be worked out from one item alone. "Group the numbers that are
within 2 of each other" has no key: 1 is close to 3 and 3 is close to 5, but 1 is not close to 5, so no label
computed from a single number can say which group it is in. That kind of problem needs sorting.

Next, in the gym: alg03 is a question about two counts, alg04 is a grouping where all the work is in finding
the key, and alg05 starts from a count.
