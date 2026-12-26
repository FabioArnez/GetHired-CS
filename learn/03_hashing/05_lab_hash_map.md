+++
id = "lab2"
title = "Lab: build a hash map"
minutes = 55
kind = "lab"
tier = "core"
requires = ["hash1", "lab1"]
leads_to = []
summary = "Build a dict of your own from buckets and chains, and see where 'O(1) on average' comes from and when it fails."
+++

**After this lab you can** build a hash map from nothing, and explain from code you wrote why a lookup is O(1)
on average, when it becomes O(n), why the table grows, and why a key must not change while it is in the table.

## What you will build, and why

Every lesson of this module leaned on one promise: a `dict` or a `set` answers "have I seen this key?" in O(1)
on average. The lesson on dicts and sets (pyds3) opened the box a little: a table of slots, and a key that goes
to slot `hash(key) % 8`. In this lab you build such a table yourself. Your class is called `HashMap`, and it
does what a small `dict` does: store a value under a key, find it again, replace it, remove it.

"How does a hash map work?" and "what happens when two keys collide?" are among the most common follow-up
questions in interviews, because nearly every solution uses a dict. After this lab your answer is the code you
wrote. As in every lab, the lesson shows no finished code. It gives you the design, the rules that must hold,
one operation to do by hand, and tests for each of the five steps.

This is how the finished class is used:

```text
m = HashMap()              an empty map with 8 buckets
m.put("pen", 3)
m.put("ink", 1)
m.put("pen", 9)            "pen" is there already: its value is replaced, still 2 pairs
len(m)             ->  2
m.get("pen")       ->  9
"ink" in m         ->  True
m.get("cup")       ->  KeyError
m.remove("ink")    ->  1
m.items()          ->  [("pen", 9)]
m.bucket_count()   ->  8
```

`HashMap` is a class. If `__init__`, `self` and `__len__` are not yet familiar, read the section "A class in
five minutes" of the lab on the dynamic array first. This lab needs one more method with double underscores:
Python calls `__contains__(self, key)` for `key in m`, and uses the `True` or `False` that it returns. A missing
key is refused with `raise KeyError(key)`, the error that a `dict` raises too.

## The design: buckets and chains

In the lesson on dicts and sets, a key that found its slot taken went on to another slot of the same table.
Your map handles a collision in the other common way, called **separate chaining**: every slot is a small list
of its own, a **bucket**, and all the keys that compute the same slot share that bucket. The list of pairs
in a bucket is called its **chain**.

```text
a HashMap with 8 buckets that holds 4 pairs     (the keys are small ints, so hash(key) is the key)

bucket 0:   []
bucket 1:   [ [9, "red"], [17, "blue"] ]     9 % 8 = 1 and 17 % 8 = 1: a collision, both are kept
bucket 2:   []
bucket 3:   [ [11, "green"] ]                11 % 8 = 3
bucket 4:   []
bucket 5:   []
bucket 6:   [ [22, "gray"] ]                 22 % 8 = 6
bucket 7:   []
```

The map is a list of buckets. A bucket is an ordinary Python list, and on a bucket you may use everything a
list offers. What is off limits in your file is `dict` and `set`, because they are the thing you are building.

Every operation on one key starts with the same three moves:

1. **Hash.** `hash(key)` turns the key into a whole number. Equal keys always give the same number.
2. **Pick the bucket.** The bucket index is `hash(key) % number_of_buckets`. The hash of a string can be
   negative, and that is no problem: with a positive number on the right, Python's `%` always gives a result
   from 0 to that number minus 1.
3. **Scan that one bucket.** Compare the key of each pair in the chain with your key, using `==`.

What happens after the scan is the difference between the methods. `get` returns the value of the pair it
found, or raises `KeyError`. `put` replaces the value of the pair it found, or adds a new pair to the chain if
there is none. `remove` takes the pair out of the chain. `in` reports whether a pair was found. No operation on
one key ever looks at a second bucket.

### Four rules that every method keeps

As in the first lab, these are the invariants: true before every call, and true again after it.

1. **A pair is in the bucket that its key computes, and nowhere else**: bucket
   `hash(key) % number_of_buckets`, with the number of buckets that the map has now.
2. **No key is in the map twice.**
3. **The map knows its number of pairs.** It keeps the count in a field and does not count the chains.
4. **The map is never more than three quarters full**: after every `put`, the number of pairs is at most
   0.75 times the number of buckets.

Each rule tells you something about the code:

- Rule 1 is why one scan of one bucket is enough. It is also the rule that growing has to repair, as the next
  section shows.
- Rule 2 is why `put` must scan before it adds: a key that is there gets a new value, and no second pair.
- Rule 3 makes `len(m)` O(1). The count changes in two places only: a `put` of a new key, and a `remove`.
- Rule 4 keeps the chains short. With at most three pairs for every four buckets, a chain holds less than
  one pair on average, however large the map is.

One trap belongs to step 1. The eight buckets must be eight separate list objects. The lesson "Change it, or
make a new one?" showed what repeating a list with `*` does: one list under several names. A map built that
way has a single chain, and every key lands in it.

## Growing: every pair moves to its new bucket

Rule 4 fixes the number of pairs that a table may hold. When a `put` of a new key makes the count larger than
0.75 times the number of buckets, the map makes a list of twice as many empty buckets and places every pair
again. Seven pairs are too many for 8 buckets, because 0.75 × 8 is 6:

```text
7 pairs in 8 buckets  ->  the map grows to 16 buckets          (only the keys are drawn)

before: 8 buckets, key % 8             after: 16 buckets, key % 16

bucket 1:   9, 17, 25                  bucket 1:    17
bucket 3:   11, 19                     bucket 3:    19
bucket 6:   22, 6                      bucket 6:    22, 6
                                       bucket 9:    9, 25
                                       bucket 11:   11
(all other buckets are empty)          (all other buckets are empty)
```

The bucket of a key depends on the number of buckets, so that number cannot change without the pairs moving.
9 was in bucket 1 because 9 % 8 is 1. In the larger table, `get(9)` looks in bucket 9 % 16, which is 9. A pair
that kept its old bucket number would still be in the map, and no lookup would ever find it. That is rule 1,
broken. So growing means: for every pair, work out the bucket again with the new number of buckets.

Growing costs one step per pair, O(n). It happens after the 7th pair, the 13th, the 25th and so on: each time
the table is twice as large, as in the dynamic array. So the cost of all the moves, spread over all the puts,
is O(1) for each `put`.

Place the keys of a small table yourself. To keep the drawing small, this map has 4 buckets and grows to 8.

::: hand show=keys,new mark=keys[k]
A hash map with 4 buckets holds the keys 13, 6, 9 and 21: bucket 1 holds 13, 9 and 21, and bucket 2 holds 6.
Four pairs are more than three quarters of 4 buckets, so the map grows to 8 buckets, and every key must be
placed again. The keys are small ints, so `hash(key)` is the key itself. The list `new` stands for the 8 new
buckets: each cell shows how many keys that bucket holds so far. For each key in turn (the marker `k` is under
it), click the cell of `new` for the bucket that the key belongs to in the table of 8 buckets. When all four
keys are placed, press Done.

```python
keys = [13, 6, 9, 21]
new = [0] * 8
for k in range(len(keys)):
    b = keys[k] % len(new)
    new[b] += 1  #! pick new[b]
```

Each key went to bucket `key % 8`: 13 to bucket 5, 6 to bucket 6, 9 to bucket 1 and 21 to bucket 5. Only the 9
is in a bucket with the number it had before. The chain of three in the old bucket 1 has split into a chain of
one and a chain of two, and that shortening of chains is what growing is for. A key from old bucket b always
lands in bucket b or in bucket b + 4, so a chain can split in two and can never merge with another one.
:::

## Build it

::: exercise llab02 build
Open the file and read its docstring: it states every method, what it returns, which errors it raises and the
exact rule for growing. Then work through the five steps in order, and run the tests after each one. One test
of step 1 reads your file and fails if it uses `dict` or `set`.
:::

## What it costs, and why it is built this way

::: predict
A hash map keeps an int key in bucket `key % buckets`. The four keys below are stored while the map has 8
buckets, and again after it has grown to 16. Each line prints a key, its bucket of 8 and its bucket of 16. What
does this print?

```python
for key in (5, 13, 21, 29):
    print(key, key % 8, key % 16)
```

With 8 buckets all four keys share bucket 5: a chain of four. With 16 buckets, 5 and 21 stay in bucket 5, and
13 and 29 move to bucket 13: two chains of two. Doubling never mixes chains. It splits each chain between the
old bucket number and that number plus the old size.
:::

::: quiz
A hash map with separate chaining holds n pairs. Its hash function is a poor one: it gives every key the same
number. What does one `get(key)` cost now?

- [ ] O(1): the bucket is found with one calculation, as always :: Finding the bucket is one step, true. But `get` must then find the key inside the bucket. How many pairs does that bucket hold here?
- [x] O(n): all n pairs are in one chain, and `get` compares the keys one after another :: Right. The map has turned into a plain list with extra work. "O(1) on average" rests on the hash function spreading the keys over the buckets. Nothing in the map itself can make up for a hash function that does not.
- [ ] O(log n): the map doubles its buckets as it fills, so the chain is halved again and again :: Doubling splits a chain only when its keys have different hashes. Here every key has the same hash, so all of them land in one bucket of the larger table again.
- [ ] O(1) amortized: a slow lookup is rare, as a growing step is :: Growing is rare because it happens once per doubling. Here every single lookup scans the full chain, so there are no cheap lookups to average with.
:::

::: quiz
Python refuses to hash a list: `hash([3, 4])` raises `TypeError`. Suppose it did not, and a list were hashed by
its contents. A program stores a pair in a hash map under `key = [3, 4]` and later runs `key.append(5)`. What
happens on the next `get(key)`?

- [ ] It finds the pair, because the bucket holds that very list object :: The pair does hold the same object. But `get` first works out a bucket from the hash, and the hash now comes from other contents. Which bucket will it scan?
- [x] It most likely scans another bucket and raises `KeyError`, although the pair is still in the map :: Right. The pair sits in the bucket that the old contents computed, and the changed key computes a different one. The rule "a pair is in the bucket that its key computes" broke without any method of the map being called. Only keys that cannot change make that rule safe, which is why lists are refused and tuples are welcome.
- [ ] The map sees that the key has changed and moves the pair to its new bucket :: The map is not told when an object it holds changes. `append` is a method of the list, and it knows nothing about the map.
- [ ] Nothing changes: the hash was worked out when the pair was stored, and is not worked out again :: `get` receives a key and nothing else, so it has to hash that key again to know where to look. A stored hash would not help it find the right bucket.
:::

::: explain
A hash map with separate chaining starts with 8 buckets. Say what `get` would cost on a map of n pairs that
never grew, what growing changes about that, and why every pair has to be placed again when the map grows.
---
With 8 buckets for ever, the n pairs are spread over 8 chains of about n/8 pairs each, and `get` scans one of
them: O(n). Growing keeps the number of buckets in step with the number of pairs, so the average chain stays
below one pair and `get` is O(1) on average. Every pair must be placed again because its bucket is
`hash(key) % number_of_buckets`, and that number has changed: a pair left under its old index is in a bucket
where no lookup will search for it. Growing costs O(n), but the table doubles each time, so the cost spread
over all puts is O(1) for each one.
:::

## Python's own dict, with keys that all collide

A lab may not show you the inside of your own class, but you can watch a real `dict` suffer from collisions in
the same way. The class `SameHash` below uses two more methods with double underscores: Python calls `__hash__` for
`hash(key)` and `__eq__` for `key == other`. Every `SameHash` key has the hash 7, so in any hash table all of
them compete for the same place. Run it, then change `n` to 2000: the time for the int keys doubles, and the
time for the colliding keys grows about four times, because each of the n operations has to pass up to n keys.

```python run
import time

class SameHash:
    def __init__(self, number):
        self.number = number

    def __hash__(self):               # Python calls this for hash(key)
        return 7                      # the same for every key: the worst hash function there is

    def __eq__(self, other):          # Python calls this for key == other
        return self.number == other.number


def fill_and_find(make_key, n):
    start = time.perf_counter()
    table = {}
    for i in range(n):
        table[make_key(i)] = i        # n puts
    total = 0
    for i in range(n):
        total += table[make_key(i)]   # n lookups
    return (time.perf_counter() - start) * 1000


n = 1000
print(f"int keys:      {fill_and_find(int, n):7.1f} ms")
print(f"SameHash keys: {fill_and_find(SameHash, n):7.1f} ms")
```

::: note What Python's dict does differently
It has no chains. A key whose slot is taken goes on to another slot of the same table, as in the lesson on
dicts and sets, which keeps everything in one block of memory and is faster on real machines. It grows when two
thirds of the table are in use, not three quarters. It never works out a key's hash twice, so growing does not
call `hash` again. It remembers the order in which the keys arrived, and your `items()` comes out in bucket
order. And the hash of a string changes from one run of Python to the next, so the order of your buckets does
too. If you know Java: its `HashMap` is built as yours is, with chains and the same three quarters.
:::

## What you have now

You have built the structure behind `dict` and `set`. "O(1) on average" now has a precise meaning for you: one
calculation to find the bucket, and a chain that stays short because the keys are spread out and the table
grows in time. The worst case is every key in one chain.
