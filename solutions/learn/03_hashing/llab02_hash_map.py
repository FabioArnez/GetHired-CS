"""llab02 · Build a Hash Map  (medium · 35 min)

Lesson: Lab: build a hash map (learn/03_hashing)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `HashMap`: a table of key -> value pairs that finds a key without searching through all of
them, as a `dict` does. Use separate chaining:

  * the map keeps a list of **buckets**; a new map has 8 of them;
  * a bucket is a plain Python list of `[key, value]` pairs (a "chain"), empty at first;
  * the pair for `key` lives in the bucket with index `hash(key) % number_of_buckets`, and nowhere else.

Do not use `dict` or `set` (or `defaultdict`, `Counter`) anywhere in the file: one of the tests reads your code
and checks this. The buckets are ordinary lists, and on them every list operation is allowed.

Interface. n is the number of pairs in the map.

    HashMap()            an empty map with 8 buckets
    len(m)               the number of pairs                                          O(1)
    m.put(key, value)    store the pair; if the key is already there, replace its      O(1) on average
                         value and keep one pair. Returns None.
    m.get(key)           the value stored for key; `KeyError` if the key is missing   O(1) on average
    key in m             True or False (write the method `__contains__`)              O(1) on average
    m.remove(key)        take the pair out and return its value; `KeyError` if        O(1) on average
                         the key is missing
    m.bucket_count()     the number of buckets                                        O(1)
    m.items()            a list of all pairs as `(key, value)` tuples, in any order   O(n + buckets)

Growth (step 4). When a `put` of a NEW key has made the number of pairs larger than three quarters of the number
of buckets (`len(m) > 0.75 * m.bucket_count()`), the map doubles its buckets (8, 16, 32, ...) and puts every
pair into the bucket that its key has in the new, larger list. So 6 pairs fit in 8 buckets and the 7th pair
makes 16. Replacing a value never grows the map, and `remove` never shrinks it.

Keys are hashable values (the tests use ints and strings) and are compared with `==`. Values can be anything.

Examples
--------
    m = HashMap()
    m.put("pen", 3); m.put("ink", 1)
    m.put("pen", 9)                  replaces: still 2 pairs
    len(m)               ->  2
    m.get("pen")         ->  9
    "ink" in m           ->  True
    "cup" in m           ->  False
    m.get("cup")         ->  KeyError
    m.remove("ink")      ->  1
    m.items()            ->  [("pen", 9)]
    m.put(3, "a"); m.put(11, "b")    3 and 11 share bucket 3 of 8, and both are kept
    m.get(11)            ->  "b"

Aim for
-------
The costs in the interface. Every operation on one key touches one bucket only.
"""

from __future__ import annotations

from typing import Any

STEPS = [
    "`__init__`, `__len__`, `put` and `get` for new keys: a pair lives in bucket `hash(key) % number of buckets`",
    "`put` replaces the value of a key that is there; `get` raises `KeyError` for a missing key; `__contains__`",
    "`remove`: take the pair out of its bucket and return its value (`KeyError` if missing)",
    "`bucket_count` and growth: past three quarters full, double the buckets and re-place every pair",
    "`items`: every `(key, value)` pair, in any order",
]

# >>> HIDE
HINTS = [
    "Step 1: two fields. `self.buckets = [[] for _ in range(8)]` and a count of the pairs. Do not write "
    "`[[]] * 8`: that is one list with eight names, so every key would land in the same chain. A helper method "
    "that returns `self.buckets[hash(key) % len(self.buckets)]` saves you from writing that line five times.",
    "Step 2: before `put` appends a pair, it must scan the bucket: `for pair in bucket:` and, if `pair[0] == key`, "
    "set `pair[1] = value` and return without counting. `get` scans in the same way and returns `pair[1]`; "
    "if the loop ends without a match, `raise KeyError(key)`. Do not return None for a missing key: None can be "
    "a stored value.",
    "Step 3: find the position of the pair in its bucket (`for i, pair in enumerate(bucket)`), take it out with "
    "`bucket.pop(i)`, subtract 1 from the count and return `pair[1]`. Return straight away: the bucket must not "
    "be changed while the loop goes on.",
    "Step 4: after a put that added a pair, test `self.size * 4 > len(self.buckets) * 3`. To grow: keep the old "
    "list of buckets in a local name, tie the field to `[[] for _ in range(2 * len(old))]`, then walk every pair "
    "of every old bucket and append it to the bucket that `hash(key) % (new number of buckets)` names. A pair "
    "that stays in its old bucket number is lost to every later lookup.",
]
# <<< HIDE


class HashMap:
    # --- step 1
    def __init__(self) -> None:
        # >>> SOLUTION
        self.buckets: list[list[list[Any]]] = [[] for _ in range(8)]  # each bucket: a list of [key, value]
        self.size = 0  # the number of pairs, so that len is O(1)
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        return self.size
        # <<< SOLUTION

    # --- step 1 (and step 2: replace; step 4: growth)
    def put(self, key: Any, value: Any) -> None:
        # >>> SOLUTION
        bucket = self._bucket(key)
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value  # the key is there: replace, do not count
                return
        bucket.append([key, value])
        self.size += 1
        if self.size * 4 > len(self.buckets) * 3:  # more than three quarters full
            self._grow()
        # <<< SOLUTION

    # --- step 1 (and step 2: KeyError)
    def get(self, key: Any) -> Any:
        # >>> SOLUTION
        for pair in self._bucket(key):
            if pair[0] == key:
                return pair[1]
        raise KeyError(key)
        # <<< SOLUTION

    # --- step 2
    def __contains__(self, key: Any) -> bool:
        # >>> SOLUTION
        for pair in self._bucket(key):
            if pair[0] == key:
                return True
        return False
        # <<< SOLUTION

    # --- step 3
    def remove(self, key: Any) -> Any:
        # >>> SOLUTION
        bucket = self._bucket(key)
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                bucket.pop(i)  # the chain is short, so this shift is cheap
                self.size -= 1
                return pair[1]
        raise KeyError(key)
        # <<< SOLUTION

    # --- step 4
    def bucket_count(self) -> int:
        # >>> SOLUTION
        return len(self.buckets)
        # <<< SOLUTION

    # --- step 5
    def items(self) -> list[tuple[Any, Any]]:
        # >>> SOLUTION
        return [(pair[0], pair[1]) for bucket in self.buckets for pair in bucket]
        # <<< SOLUTION

    # >>> HIDE
    def _bucket(self, key: Any) -> list[list[Any]]:
        """The one bucket in which `key` is, if it is in the map at all."""
        return self.buckets[hash(key) % len(self.buckets)]

    def _grow(self) -> None:
        """Twice as many buckets. The bucket of a key depends on their number, so every pair is placed again."""
        old = self.buckets
        self.buckets = [[] for _ in range(2 * len(old))]
        for bucket in old:
            for pair in bucket:
                self._bucket(pair[0]).append(pair)
    # <<< HIDE


# >>> HIDE
# Notes
# -----
# Costs: `put`, `get`, `in` and `remove` hash the key (one step for an int, the length of a string), go to one
#   bucket and scan it. With at most 0.75 pairs per bucket on average, the scan is O(1) on average. Worst case
#   O(n): every key in one bucket. Growth is O(n) and happens after 6, 12, 24, ... pairs, so `put` is O(1)
#   amortised, by the argument that made `append` cheap in the dynamic-array lab. Memory: O(n).
# The invariant that carries everything: a pair is in bucket hash(key) % (current number of buckets). `get`
#   relies on it to look in one place; growth has to restore it for every pair, because the divisor changed.
# `[[]] * 8` is the classic first bug (one list, eight names), and returning None for a missing key the second
#   (a stored None then looks missing).
# What Python's own dict does differently:
#   - No chains. The pairs sit in the table itself, and a key whose slot is taken goes on to another slot chosen
#     by a fixed rule ("open addressing", the scheme of the lesson on dicts and sets). That keeps everything in
#     one block of memory, which is much faster on real hardware than following a list per bucket.
#   - It grows when two thirds of the table are in use, not three quarters.
#   - It never works out a key's hash twice: the hash is kept beside the key in the table, or inside the string
#     object itself. So growing does not call `hash` again, and most unequal keys are told apart by comparing
#     two numbers before `==` is tried.
#   - It remembers insertion order (the pairs are kept in a separate compact array in order of arrival; the hash
#     table holds positions in that array). Your `items()` comes out in bucket order.
#   - Strings are hashed with a key chosen at random when Python starts, so that nobody can prepare keys that
#     all collide.
# Follow-up questions: "what if all keys collide?" (O(n) per operation; Java's HashMap turns a long chain into a
#   balanced tree to cap it at O(log n)). "How would you delete in open addressing?" (leave a marker, or the
#   probe sequence of later keys breaks). "Why is the number of buckets a power of two?" (`hash % 2**k` is one
#   bit mask; the price is that only the low bits of the hash are used).
# <<< HIDE
