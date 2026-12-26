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


class HashMap:
    # --- step 1
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 1 (and step 2: replace; step 4: growth)
    def put(self, key: Any, value: Any) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 1 (and step 2: KeyError)
    def get(self, key: Any) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2
    def __contains__(self, key: Any) -> bool:
        # TODO: your code here
        raise NotImplementedError

    # --- step 3
    def remove(self, key: Any) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 4
    def bucket_count(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 5
    def items(self) -> list[tuple[Any, Any]]:
        # TODO: your code here
        raise NotImplementedError
