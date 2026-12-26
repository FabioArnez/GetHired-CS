+++
id = "pyds3"
title = "Dicts and sets: finding without searching"
minutes = 45
tier = "core"
requires = ["cost1", "pyds1", "pyds2"]
leads_to = ["py01", "py02"]
summary = "Explain how a hash table finds a key in O(1) on average, and choose between a list, a set and a dict."
+++

**After this lesson you can** explain in plain steps how a dict or a set finds a key without searching, say
what each of their operations costs, and choose between a list, a set and a dict when a program keeps asking
"is x in here?".

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A program receives a list of 100 000 blocked user names. Then, for each of a million messages, it must decide
whether the sender is blocked. What is the best way to hold the blocked names?

- [ ] Keep the list and write `sender in blocked` :: On a list, `in` compares the sender with one name after another: up to 100 000 comparisons for each of the million messages.
- [ ] Sort the list once, so that `sender in blocked` becomes fast :: `in` does not know that a list is sorted. It still walks from the left, one name at a time.
- [x] Build `set(blocked)` once and ask the set :: Yes. A set computes from the name where that name would be stored, and looks only there: about one step per message, however many names there are.
- [ ] It makes no difference: `in` costs the same on every container :: The word is the same, the work behind it is not. Count what `in` has to do on a list of 100 000 names.
:::

## The problem: a list has to search

A list finds things by position: `nums[i]` is one step. Asked for a *value*, it has nothing to compute with. It
compares the value with slot 0, then slot 1, and so on. `x in nums` and `nums.index(x)` are scans: O(n).

| values in the list | comparisons for one `x in nums` when `x` is not there |
|---|---|
| 1 000 | 1 000 |
| 1 000 000 | 1 000 000 |

One scan is harmless. A scan inside a loop is where solutions become too slow: m questions cost n × m
comparisons.

Run this. Then change `20_000` to `40_000`: the list takes about twice as long, because every scan is twice as
long. The time for the set does not grow.

```python run
import time

n = 20_000
as_list = list(range(n))
as_set = set(as_list)
questions = range(n - 2000, n)      # 2000 values that sit near the end of the list

for name, container in (("list", as_list), ("set", as_set)):
    start = time.perf_counter()
    found = 0
    for q in questions:
        if q in container:
            found += 1
    print(f"{name}: {found} found in {(time.perf_counter() - start) * 1000:.2f} ms")
```

## The idea: compute where to look

A list is fast by position because the place of slot `i` can be computed. A **hash table** gets the same
speed for values, by computing a slot from the value itself. Three steps:

1. **Hash.** Compute a whole number from the key. Python does this with `hash(key)`.
2. **Slot.** Turn that number into a position in the table: the remainder after dividing by the number of
   slots.
3. **Look only there.** One slot, not all of them.

`dict` and `set` are hash tables. A **key** is whatever you look things up by: a member of a set, or the part
before the colon in a dict.

For a small whole number (zero or positive), `hash` is the number itself, so `hash(20)` is 20, and you can
follow the steps by hand. Here is a table with 8 slots that holds the keys 11, 20 and 6:

```text
key    hash(key)    hash % 8    goes into
 11       11           3         slot 3
 20       20           4         slot 4
  6        6           6         slot 6

slot:    0     1     2     3     4     5     6     7
      +-----+-----+-----+-----+-----+-----+-----+-----+
      |     |     |     | 11  | 20  |     |  6  |     |
      +-----+-----+-----+-----+-----+-----+-----+-----+

20 in table?    hash 20,  20 % 8 = 4,  slot 4 holds 20     ->  True, after one look
13 in table?    hash 13,  13 % 8 = 5,  slot 5 is empty     ->  False, after one look
```

Look at what does not appear in these steps: the number of keys in the table. Finding 20 takes one look with
three keys, and one look with three million. That is the whole trick.

A set stores only the keys. A dict stores, in the same slot, the key **and** the value that belongs to it; the
steps are the same. The picture is simplified (the real tables are laid out more cleverly), but the three
steps are what really happens.

::: predict
A hash table has 8 slots, and a key goes into slot `hash(key) % 8`. For a small whole number, `hash` gives the
number itself. Which slot does each of these keys get?

```python
slots = 8
for key in (11, 20, 6, 27):
    print(key, hash(key) % slots)
```

11 divided by 8 leaves 3, 20 leaves 4, 6 leaves 6. 27 is 3 × 8 + 3, so it leaves 3 as well: the same slot as
11. Two keys that want one slot is an everyday event, and the table has to cope with it.
:::

## Two keys, one slot

There are far more possible keys than slots, so sometimes two different keys get the same slot. That is a
**collision**. The table keeps both keys:

- **Storing.** If the slot already holds a *different* key, the table goes on to another slot, chosen by a
  fixed rule, until it finds a free one.
- **Looking up.** Go to the computed slot and compare the key that is stored there with the key you are asking
  about, using `==`. Equal: found. Different: follow the same rule to the next slot. Empty: the key is not in
  the table.

```text
store 27:    27 % 8 = 3, but slot 3 holds 11, a different key.
             The rule names another slot (here: slot 0). It is free, so 27 goes there.

slot:    0     1     2     3     4     5     6     7
      +-----+-----+-----+-----+-----+-----+-----+-----+
      | 27  |     |     | 11  | 20  |     |  6  |     |
      +-----+-----+-----+-----+-----+-----+-----+-----+

27 in table?    slot 3 holds 11, not 27  ->  the rule says slot 0  ->  it holds 27
                ->  True, after two looks
```

This is why the key itself is stored in the slot: reaching a slot is not enough, the key found there has to be
compared.

Now step through a toy table of 8 slots, written as a list in which an empty slot holds `None`. Its rule for a
slot that is taken is the plainest one there is: try the next slot to the right, and after slot 7 go round to
slot 0. Python's own rule jumps about more, but the steps are the same. The keys are small whole numbers, so
`hash(key)` is the key itself, and the program writes `key % 8`.

::: trace
The first loop stores three keys. The second loop looks up two keys, one that is not in the table and one that
is. The marker `i` shows the slot that is being looked at.

```python
slots = [None] * 8
for key in [9, 22, 17]:
    i = key % 8  #? i
    while slots[i] is not None and slots[i] != key:
        i = (i + 1) % 8  #? i
    slots[i] = key
for key in [25, 17]:
    i = key % 8
    while slots[i] is not None and slots[i] != key:
        i = (i + 1) % 8
    found = slots[i] == key  #? found
    print(key, found)
```

9 and 17 both computed slot 1, and the table kept both: 17 went one slot further. The lookup for 25 also
started at slot 1, passed two other keys and stopped at an empty slot, which is how a table knows that a key is
absent. The lookup for 17 took the same two looks as storing it. Neither lookup went near slot 6.
:::

**The table grows before it fills.** The fuller a table, the more collisions. So Python does not let it get
full: when about two thirds of the slots of a dict are in use, it builds a larger table and puts every key into
its new slot. That move costs O(n), but it is rare, so the cost per insertion, averaged over many insertions,
stays constant. It is the same averaging that makes `append` on a list cheap.

**What it costs.** Because the table is always partly empty, a lookup looks at one slot most of the time, and
sometimes at two or three. Looking up, inserting and deleting are **O(1) on average**. The worst case is O(n):
if very many keys land on the same slots, a lookup has to step through all of them. With Python's hash
functions and ordinary keys (numbers, strings, tuples) that does not happen in practice, and it is not what
you plan for. In an interview, say "O(1) on average" and move on. One more honest detail: hashing a string or a
tuple reads all of it, so a long key costs time in proportion to its length.

::: quiz
A set of whole numbers has 8 slots, and a number goes into slot `number % 8`. The set already holds 11, in
slot 3. Now `add(27)` is called, and 27 % 8 is 3 as well. What happens?

- [ ] 27 replaces 11, because a slot holds one key :: A slot does hold one key, but the table has other slots. If keys could push each other out, `11 in s` would turn False although nobody removed 11.
- [x] 27 goes into another slot, found by a fixed rule :: Right. A later lookup for 27 finds 11 in slot 3, compares the two keys, sees that they differ, and follows the same rule to the slot that holds 27.
- [ ] Python raises an error, because the slot is taken :: Two keys wanting one slot happens all the time, and the table deals with it by itself. Your code never notices.
- [ ] Nothing: the set treats 27 as already present :: That would make 11 and 27 the same member. The table compares the keys themselves with `==`, so the same slot does not mean the same key.
:::

## Keys must be hashable

The slot is computed from the contents of the key. Suppose a key could change after it was stored: its hash
would change, a lookup would compute a different slot, and the entry, still sitting in the old slot, would
never be found again. Python prevents this. Among the built-in types, it only hashes those whose contents
cannot change. Such values are called **hashable**.

- Hashable: `int`, `float`, `str`, `bool`, `None`, and a tuple (an immutable row of values, written
  `(3, 4)`) whose elements are all hashable.
- Not hashable: `list`, `dict` and `set`, because they can be changed in place.

::: predict
Each of these five values is tried as a dict key. Where Python refuses, the code catches the error and prints
its name. What is printed?

```python
for key in (7, "seven", (7, 7), [7, 7], (7, [7])):
    try:
        table = {key: "stored"}
        print(type(key).__name__, "ok")
    except TypeError as err:
        print(type(key).__name__, type(err).__name__)
```

A number, a string and a tuple of numbers cannot change, so they are accepted. The list can change, and Python
refuses it; the full message is `TypeError: unhashable type: 'list'`. The last key is a tuple, but it contains
a list, and the hash of a tuple is computed from all of its elements, so it is refused for the same reason.
:::

When you want to use a list as a key, convert it first: `tuple(nums)`. This rule is about keys only. The
*values* in a dict can be anything, lists included.

## Dict operations and what they cost

A dict is written `{"pen": 3, "ink": 1}`, and an empty one `{}`. `dict(pairs)` builds a dict from a list of
`(key, value)` tuples, and `dict(zip(keys, values))` from two lists.

| operation | what it does | cost |
|---|---|---|
| `d[k]` | the value for key `k`; raises `KeyError` if `k` is missing | O(1) average |
| `d[k] = v` | inserts the key, or overwrites its value | O(1) average |
| `k in d` | is `k` one of the keys? | O(1) average |
| `d.get(k, default)` | the value, or `default` if `k` is missing; stores nothing | O(1) average |
| `d.setdefault(k, default)` | the value; if `k` is missing, first stores `default` for it | O(1) average |
| `del d[k]` | removes the key and its value; raises `KeyError` if missing | O(1) average |
| `len(d)` | the number of keys | O(1) |
| `for k in d`, `for k, v in d.items()` | every entry, in insertion order | O(n) |
| `v in d.values()` | is `v` one of the values? A scan | O(n) |

Three things to remember from the table:

- **A missing key.** `d[k]` raises, `d.get(k, default)` gives you the default, and `d.setdefault(k, default)`
  also stores the default in the dict.
- **Order.** A dict remembers the order in which its keys were first inserted, and loops go in that order.
  Overwriting a value leaves the key where it was. Deleting a key and inserting it again puts it at the end.
- **A dict finds by key, not by value.** "Which key has the value 5?" is a scan over all the entries: O(n).

::: predict
Keep the dict on paper as you go. What do the two `print` lines show?

```python
stock = {"pen": 3, "ink": 1}
stock["cup"] = 5
stock["pen"] = 9
del stock["ink"]
stock["ink"] = 2
print(list(stock.items()))

a = stock.get("hat", 0)
b = stock.setdefault("jar", 0)
print(a, b, "hat" in stock, "jar" in stock, len(stock))
```

`pen` keeps its first place when its value is overwritten. `ink` was deleted and inserted again, so it now
comes last. Both `get` and `setdefault` return the default 0, but only `setdefault` stores it: `jar` is now a
key and `hat` is not, which makes four keys.
:::

### Two conveniences: `defaultdict` and `Counter`

Both live in the `collections` module. Both are dicts with one extra behaviour, and every operation costs what
it costs on a dict.

```python
from collections import Counter, defaultdict

groups = defaultdict(list)      # a missing key starts as list(), an empty list
groups["even"].append(2)        # no KeyError: the key "even" is created on first use
groups["even"].append(4)
groups["odd"].append(1)         # groups is now {"even": [2, 4], "odd": [1]}

letters = Counter("banana")     # counts what it is given, in one pass: O(n)
letters["a"]                    # 3
letters["z"]                    # 0, not a KeyError
```

A `defaultdict` creates the missing key even when you only read `groups[key]`, so test with `key in groups`
when you do not want that. You do not need these two for the rest of this lesson. The next module uses them
for counting and grouping.

## Sets: keys without values

A set is the same hash table with keys only. Write `{3, 1, 2}` or `set(nums)`. The empty set is `set()`,
because `{}` is an empty dict.

- `x in s`: O(1) on average. This is what a set is for.
- `s.add(x)`: O(1) on average. Adding a value that is already there changes nothing: a set holds each value
  once.
- `s.discard(x)`: O(1) on average. Removes `x` if it is there. `s.remove(x)` does the same but raises
  `KeyError` if it is not.
- `set(nums)`: O(n). The quick way to remove duplicates. `set(d)` is the set of the keys of a dict `d`.
- `a | b`, the union (in `a` or in `b`): O(len(a) + len(b)).
- `a & b`, the intersection (in both): O(the size of the smaller set), on average.
- `a - b`, the difference (in `a` but not in `b`): O(len(a)), on average.

**A set has no order that you may rely on**, and no positions: `s[0]` is an error. Looping over a set, or
printing it, goes through the slots, and which slot a value sits in depends on its hash and on the size of the
table. When the order matters, ask for one: `sorted(s)` is a sorted list, for O(n log n).

Run this a few times and watch the third line.

```python run
print({3, 1, 2})                # looks sorted, but only because small numbers fall into slot order
print({16, 1})                  # not sorted: with 8 slots, 16 goes into slot 0
words = {"pear", "fig", "apple", "kiwi"}
print(words)                    # the order can change from one run to the next
print(sorted(words))            # when you need an order, ask for it
```

The third line changes because Python starts every run with different hash values for strings. So
`set(nums)` removes duplicates, but it also forgets the order in which the values came.

::: predict
What does this print? `sorted` is there because a set has no order of its own.

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}
print(sorted(a | b), sorted(a & b), sorted(a - b))

nums = [5, 3, 5, 1, 3]
unique = set(nums)
unique.add(1)
unique.discard(9)
print(len(unique), sorted(unique))
```

The union has every value that is in either set, once. The intersection has the values that are in both, and
the difference the values of `a` that are not in `b`. `set(nums)` keeps one copy each of 5, 3 and 1. Adding 1
again changes nothing, and discarding a value that is not there is not an error.
:::

## List, set or dict?

| | list | set | dict |
|---|---|---|---|
| "is x in here?" | O(n): compares slot after slot | O(1) on average | O(1) on average, asks about the keys |
| finds by | position: `nums[i]` | the value itself | the key: `d[key]` gives its value |
| order | the order you gave it | none that you may rely on | the order in which keys were inserted |
| duplicates | allowed | impossible | each key once |
| what can go in | anything | hashable values | hashable keys, any values |
| memory | least | more: the table is partly empty | most: keys and values |

The choice, in three lines:

- You ask "is x in here?" once or twice: `in` on the list will do. Building a set costs O(n) itself.
- You ask it many times: build a set once, in O(n), and every question is O(1) on average.
- You need something that belongs to x (a count, a position, a price): a dict, with x as the key.

::: note Coming from Java or C++
`dict` is `HashMap` or `std::unordered_map`, and `set` is `HashSet` or `std::unordered_set`. Python has no
built-in `TreeMap` or `std::map`: nothing keeps the keys sorted, so "the next key after x" is not a dict
operation. You do not write `hashCode` and `equals` for the built-in types: numbers, strings and tuples are
hashed and compared by their contents.
:::

## Your turn

::: arrange
A walk on a grid starts in cell (0, 0) and makes the given moves. Build a function that counts the different
cells the walk touches. A cell is a tuple, so it can be a member of a set.

```python
def distinct_cells(moves):
    row, col = 0, 0
    cells = {(row, col)}
    for d_row, d_col in moves:
        row, col = row + d_row, col + d_col
        cells.add((row, col))
    return len(cells)

print(distinct_cells([(0, 1), (1, 0), (0, -1), (-1, 0), (0, 1)]))
```
:::

::: exercise lpy05 complete
A dict as a lookup table: built once, then asked many times. Both loops are given; fill in the line that
stores and the line that looks up.
:::

::: exercise lpy06 write
On your own, and this time you need both structures. Decide which questions go to a set and which to a dict.
:::

::: explain
A list cannot be a dict key, but a tuple with the same contents can. In your own words: what would go wrong
inside the hash table if Python accepted a list as a key, and the list was changed afterwards?
---
A dict finds a key by computing a slot from the key's contents. If a list were stored as a key and then
changed, its hash would be different, and so would the slot that a lookup computes. The lookup would go to the
new slot and miss the entry, which still sits in the old one. A tuple cannot change after it is built, so its
slot is always the same.
:::

## How to recognise it

Reach for a set or a dict when a problem says "look up", "is it one of", "distinct", "in both", or "how many
of each", and whenever a slow solution searches a list inside a loop. Build the table once and ask it many
times.

A hash table does not help when the question is about order: the smallest key, the next larger value,
everything between two bounds. The slots say nothing about which key is bigger. Sorting, binary search and
heaps, later in this module, answer those questions.

In this lesson the table was always built first and questioned afterwards. The next module, on hashing, starts
with the lesson "Have I seen this before?": it fills the table *while* it walks through the input, and that
turns many nested loops into a single pass.

In the gym, py01 counts with a `Counter` and py02 groups with a `defaultdict`.
