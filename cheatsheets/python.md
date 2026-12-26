# Python cheat sheet

Quick lookup for live coding: the standard-library call you half remember, what it returns, what it costs, and the
trap next to it. Drilled in py01 to py14 and used in every algorithms and practical-engineering exercise; the
long-form explanations are in the track guide (`exercises/00_python_warmups/README.md`).

Every snippet runs as written, top to bottom. `# -> value` shows what the line evaluates to, and the gym's tooling
tests check every one of those values (and every **Result** column below). All snippets assume these imports:

```python
from __future__ import annotations
import copy, heapq, math, operator, queue, re, sys, threading, time
from bisect import bisect_left, bisect_right, insort
from collections import Counter, OrderedDict, defaultdict, deque, namedtuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from functools import cache, cmp_to_key, lru_cache, partial, reduce
from itertools import (accumulate, batched, chain, combinations, combinations_with_replacement, compress, count,
                       groupby, islice, pairwise, permutations, product, starmap, takewhile, zip_longest)
```

## I want to... (quick answers)

The examples use these values:

```python
xs = [5, 9, 2, 9]
s = "banana"
d = {"a": 2, "b": 5}
grid = [[1, 2, 3], [4, 5, 6]]
```

| I want to... | Code | Result |
|---|---|---|
| count each item | `Counter(s)` | `Counter({'a': 3, 'n': 2, 'b': 1})` |
| the most common item | `Counter(s).most_common(1)[0][0]` | `'a'` |
| remove duplicates, keep the order | `list(dict.fromkeys(s))` | `['b', 'a', 'n']` |
| unique values, sorted | `sorted(set(xs))` | `[2, 5, 9]` |
| index of the (first) maximum | `xs.index(max(xs))` | `1` |
| argmax with a key function | `max(range(len(xs)), key=xs.__getitem__)` | `1` |
| indices that would sort `xs` | `sorted(range(len(xs)), key=xs.__getitem__)` | `[2, 0, 1, 3]` |
| every index of a value | `[i for i, x in enumerate(xs) if x == 9]` | `[1, 3]` |
| first item matching, or a default | `next((x for x in xs if x > 6), None)` | `9` |
| k largest / k smallest | `heapq.nlargest(2, xs)` | `[9, 9]` |
| count items matching a condition | `sum(x > 4 for x in xs)` | `3` |
| the key with the largest value | `max(d, key=d.get)` | `'b'` |
| sort a dict by value, descending | `sorted(d.items(), key=lambda kv: -kv[1])` | `[('b', 5), ('a', 2)]` |
| invert a dict | `{v: k for k, v in d.items()}` | `{2: 'a', 5: 'b'}` |
| merge dicts (right side wins) | `d \| {"b": 0, "c": 1}` | `{'a': 2, 'b': 0, 'c': 1}` |
| build a dict from two lists | `dict(zip("xy", [1, 2]))` | `{'x': 1, 'y': 2}` |
| reverse | `xs[::-1]` | `[9, 2, 9, 5]` |
| the last k items | `xs[-2:]` | `[2, 9]` |
| running sums (prefix sums) | `list(accumulate(xs, initial=0))` | `[0, 5, 14, 16, 25]` |
| differences of neighbours | `[b - a for a, b in pairwise(xs)]` | `[4, -7, 7]` |
| flatten one level | `[x for row in grid for x in row]` | `[1, 2, 3, 4, 5, 6]` |
| transpose | `[list(col) for col in zip(*grid)]` | `[[1, 4], [2, 5], [3, 6]]` |
| chunks of size 2 | `list(batched(xs, 2))` | `[(5, 9), (2, 9)]` |
| a 2-D grid without shared rows | `[[0] * 3 for _ in range(2)]` | `[[0, 0, 0], [0, 0, 0]]` |
| all / any | `all(x > 0 for x in xs)` | `True` |
| smallest of a possibly empty list | `min([], default=0)` | `0` |
| sort the characters of a string | `"".join(sorted(s))` | `'aaabnn'` |
| a palindrome check | `s == s[::-1]` | `False` |
| letter to 0..25 | `ord("c") - ord("a")` | `2` |
| 0..25 to letter | `chr(2 + ord("a"))` | `'c'` |
| digits of a number | `[int(c) for c in str(4096)]` | `[4, 0, 9, 6]` |
| integer to binary text | `f"{10:b}"` | `'1010'` |
| parse a base-2 string | `int("1010", 2)` | `10` |
| ceiling division | `-(-7 // 2)` | `4` |
| integer square root | `math.isqrt(17)` | `4` |
| intersection of two collections | `set(xs) & {2, 3}` | `{2}` |

## Containers and what they cost

| Structure | Fast (O(1) or amortised) | Slow (O(n)) | Notes |
|---|---|---|---|
| `list` | `xs[i]`, `xs.append(x)`, `xs.pop()`, `len(xs)` | `x in xs`, `xs.pop(0)`, `xs.insert(0, x)`, `xs.remove(x)`, `xs.index(x)`, slicing `xs[a:b]` | `xs.sort()` is O(n log n) and returns `None` |
| `dict` | `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get(k, 0)` | iterating, `d.values()` search | insertion-ordered since 3.7 |
| `set` | `add`, `discard`, `in` | iterating; `a & b` is O(min(len a, len b)) | `remove` raises if missing, `discard` does not |
| `collections.deque` | `append`, `appendleft`, `pop`, `popleft` | `dq[i]` in the middle | `deque(maxlen=k)` drops from the other end |
| `heapq` on a list | `h[0]` peek | `x in h`, removing an arbitrary item | push / pop O(log n), `heapify` O(n) |
| `str` | `s[i]`, `len(s)` | `s + t` (copies), `s.find(t)`, `t in s`, `s.replace` | immutable: build a list, then `"".join(parts)` |
| sorted `list` + `bisect` | `bisect_left` O(log n) | `insort` O(n) (the shift) | the stdlib has no balanced tree / SortedList |

Hashable means usable as a dict key or set element: `int`, `str`, `tuple` of hashables, `frozenset`, frozen
dataclasses. Not `list`, `dict` or `set`; convert first with `tuple(xs)`, `frozenset(s)` or
`tuple(sorted(counter.items()))`.

## Lists, slicing and copies

```python
xs = [3, 1, 2]
xs.append(4); xs.extend([5, 6]); xs.insert(0, 0)
xs                                     # -> [0, 3, 1, 2, 4, 5, 6]
xs.pop()                               # -> 6  last item, O(1); pop(0) is O(n)
xs.remove(3); xs                       # -> [0, 1, 2, 4, 5]  first occurrence; ValueError if missing
xs.index(4)                            # -> 3
xs[1:3], xs[::2], xs[::-1]             # -> ([1, 2], [0, 2, 5], [5, 4, 2, 1, 0])
xs[-1], xs[-2:]                        # -> (5, [4, 5])
del xs[0]; xs                          # -> [1, 2, 4, 5]
xs[1:3] = [9]; xs                      # -> [1, 9, 5]  slice assignment can change the length

first, *rest = [1, 2, 3]; rest         # -> [2, 3]
a, b = 1, 2; a, b = b, a; (a, b)       # -> (2, 1)
```

```python
nested = [[1], [2]]
alias = nested                         # same object: changes show in both
shallow = nested.copy()                # new outer list, SAME inner lists (also nested[:] and list(nested))
deep = copy.deepcopy(nested)           # copies all the way down
nested[0].append(9)
shallow, deep                          # -> ([[1, 9], [2]], [[1], [2]])
alias is nested, shallow is nested     # -> (True, False)
```

## Dicts and sets

```python
d = {"a": 1}
d.get("z", 0)                          # -> 0  no KeyError
d.setdefault("b", []).append(3); d     # -> {'a': 1, 'b': [3]}
d.pop("a")                             # -> 1
d.pop("zz", None)                      # -> None  pop with a default never raises
d | {"c": 2}                           # -> {'b': [3], 'c': 2}  merge into a new dict (3.9+)
d.update(c=2); list(d.items())         # -> [('b', [3]), ('c', 2)]
"b" in d, [3] in d.values()            # -> (True, True)  the second is an O(n) scan
d.keys() & {"b", "x"}                  # -> {'b'}  key views support set operations
dict.fromkeys("ab", 0)                 # -> {'a': 0, 'b': 0}  never fromkeys(keys, []): one shared list
```

```python
a, b = {1, 2, 3}, {2, 3, 4}
a & b, a | b, a - b, a ^ b             # -> ({2, 3}, {1, 2, 3, 4}, {1}, {1, 4})
{1, 2} <= a, a.isdisjoint({7})         # -> (True, True)
seen = set(); seen.add(5); seen.discard(42); seen   # -> {5}  discard ignores missing items
frozenset({1, 2}) in {frozenset({2, 1})}            # -> True  frozensets are hashable
```

## collections

```python
c = Counter("abracadabra")
c                                      # -> Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
c["z"]                                 # -> 0  missing keys count as 0
c.most_common(2)                       # -> [('a', 5), ('b', 2)]  ties keep first-seen order
c.total()                              # -> 11  (3.10+)
Counter("listen") == Counter("silent") # -> True  anagram check
c1, c2 = Counter(a=3, b=1), Counter(a=1, b=2)
c1 + c2, c1 - c2, c1 & c2, c1 | c2     # -> (Counter({'a': 4, 'b': 3}), Counter({'a': 2}), Counter({'a': 1, 'b': 1}), Counter({'a': 3, 'b': 2}))
```

```python
groups = defaultdict(list)             # missing key -> a fresh empty list
for word in ["eat", "tea", "tan"]:
    groups["".join(sorted(word))].append(word)
dict(groups)                           # -> {'aet': ['eat', 'tea'], 'ant': ['tan']}
degree = defaultdict(int); degree["x"] += 1; degree["x"]   # -> 1
```

```python
dq = deque([1, 2, 3])
dq.appendleft(0); dq.append(4); dq     # -> deque([0, 1, 2, 3, 4])
dq.popleft(), dq.pop()                 # -> (0, 4)
dq.rotate(1); dq                       # -> deque([3, 1, 2])
last3 = deque(maxlen=3); last3.extend(range(5)); last3   # -> deque([2, 3, 4], maxlen=3)
```

```python
lru = OrderedDict(a=1, b=2, c=3)
lru.move_to_end("a")                   # mark "a" as most recently used
lru.popitem(last=False)                # -> ('b', 2)  evict the least recently used

Point = namedtuple("Point", "x y")
p = Point(1, 2); p.x, p._replace(y=5)  # -> (1, Point(x=1, y=5))  a light, immutable, hashable record
```

## heapq: a min-heap on a plain list

```python
h = [5, 1, 4]
heapq.heapify(h)                       # in place, O(n)
heapq.heappush(h, 3)
h[0]                                   # -> 1  smallest, without popping
heapq.heappop(h), heapq.heappop(h)     # -> (1, 3)
heapq.heappushpop(h, 2)                # -> 2  push then pop in one O(log n) call (size-k heaps)
heapq.heapreplace(h, 0)                # -> 4  pop then push
heapq.nsmallest(2, [7, 3, 9, 1])       # -> [1, 3]
list(heapq.merge([1, 4], [2, 3]))      # -> [1, 2, 3, 4]  lazy k-way merge of sorted inputs
```

```python
maxh = []
for x in [5, 1, 4]:
    heapq.heappush(maxh, -x)           # max-heap: push negated keys
-maxh[0]                               # -> 5

tasks, tie = [], count()               # a counter breaks ties, so the payloads are never compared
heapq.heappush(tasks, (2, next(tie), {"name": "write"}))
heapq.heappush(tasks, (2, next(tie), {"name": "test"}))
heapq.heappop(tasks)[2]                # -> {'name': 'write'}
```

- k largest of n in O(n log k): keep a **min**-heap of size k, pop when it grows past k (alg47).
- No decrease-key: push the new priority and skip stale entries when you pop them (Dijkstra in the algorithms sheet).

## bisect: binary search on a sorted list

```python
a = [1, 2, 2, 2, 5]
bisect_left(a, 2), bisect_right(a, 2)  # -> (1, 4)  first index >= x, first index > x
bisect_right(a, 2) - bisect_left(a, 2) # -> 3  occurrences of 2
bisect_left(a, 3)                      # -> 4  where 3 would go
bisect_left(a, 3) - 1                  # -> 3  index of the last item < 3 (check >= 0)
i = bisect_left(a, 5); i < len(a) and a[i] == 5   # -> True  membership in O(log n)
insort(a, 3); a                        # -> [1, 2, 2, 2, 3, 5]  O(n) because of the shift
bisect_left([(1, "x"), (4, "y")], 4, key=lambda p: p[0])   # -> 1  key= applies to the items (3.10+)
```

## Sorting and choosing

```python
words = ["bb", "a", "ccc", "dd"]
sorted(words, key=len)                         # -> ['a', 'bb', 'dd', 'ccc']  stable: ties keep their order
sorted(words, key=lambda w: (-len(w), w))      # -> ['ccc', 'bb', 'dd', 'a']  length desc, then alphabetical
sorted(words, key=len, reverse=True)           # -> ['ccc', 'bb', 'dd', 'a']
sorted(["b", "A", "c"], key=str.lower)         # -> ['A', 'b', 'c']
words.sort(); words                            # -> ['a', 'bb', 'ccc', 'dd']  in place, returns None
max(["bb", "a"], key=len), min([], default=None)   # -> ('bb', None)

def compare(x: str, y: str) -> int:            # "largest number": order by concatenation
    return -1 if x + y > y + x else 1

"".join(sorted(["3", "30", "34", "5", "9"], key=cmp_to_key(compare)))   # -> '9534330'
```

Two-key sort where one key cannot be negated (strings descending): sort by the secondary key first, then by the
primary one. Sorts are stable, so the earlier order survives among ties.

## Comprehensions, iterators and generators (py03, py09)

```python
[x * x for x in range(6) if x % 2]             # -> [1, 9, 25]  filter goes AFTER for
[x if x > 0 else 0 for x in [-1, 2]]           # -> [0, 2]  if-else goes BEFORE for
{w: len(w) for w in ["hi", "hey"]}             # -> {'hi': 2, 'hey': 3}
{c for c in "hello"}                           # -> {'h', 'e', 'l', 'o'}
sum(x * x for x in range(4))                   # -> 14  a generator expression builds no list
[(r, c) for r in range(2) for c in range(2)]   # -> [(0, 0), (0, 1), (1, 0), (1, 1)]  outer loop first
```

```python
def flatten(items):
    for x in items:
        if isinstance(x, list):
            yield from flatten(x)              # delegate to the inner generator
        else:
            yield x

list(flatten([1, [2, [3, 4]], 5]))             # -> [1, 2, 3, 4, 5]

def chunks(iterable, n: int):
    it = iter(iterable)
    while batch := list(islice(it, n)):        # walrus: assign and test in one go
        yield batch

list(chunks(range(5), 2))                      # -> [[0, 1], [2, 3], [4]]
```

```python
it = iter([1, 2, 3])
next(it)                                       # -> 1
list(it)                                       # -> [2, 3]  consumes the rest
next(it, "done")                               # -> 'done'  a default instead of StopIteration
gen = (x for x in range(3)); list(gen), list(gen)   # -> ([0, 1, 2], [])  generators are single-use
```

## itertools

| Want | Code | Result |
|---|---|---|
| prefix sums | `list(accumulate([1, 2, 3], initial=0))` | `[0, 1, 3, 6]` |
| running maximum | `list(accumulate([3, 1, 4], max))` | `[3, 3, 4]` |
| neighbouring pairs | `list(pairwise("abc"))` | `[('a', 'b'), ('b', 'c')]` |
| k-subsets, in input order | `list(combinations("abc", 2))` | `[('a', 'b'), ('a', 'c'), ('b', 'c')]` |
| subsets with repetition | `list(combinations_with_replacement("ab", 2))` | `[('a', 'a'), ('a', 'b'), ('b', 'b')]` |
| orderings | `list(permutations("ab"))` | `[('a', 'b'), ('b', 'a')]` |
| Cartesian product | `list(product("ab", repeat=2))` | `[('a', 'a'), ('a', 'b'), ('b', 'a'), ('b', 'b')]` |
| run-length encoding | `[(k, len(list(g))) for k, g in groupby("aaabcc")]` | `[('a', 3), ('b', 1), ('c', 2)]` |
| flatten one level | `list(chain.from_iterable([[1, 2], [3]]))` | `[1, 2, 3]` |
| first n of an iterator | `list(islice(count(10), 3))` | `[10, 11, 12]` |
| chunks (3.12+) | `list(batched("abcde", 2))` | `[('a', 'b'), ('c', 'd'), ('e',)]` |
| zip, padding the shorter | `list(zip_longest("ab", "x", fillvalue="-"))` | `[('a', 'x'), ('b', '-')]` |
| select by a mask | `list(compress("abc", [1, 0, 1]))` | `['a', 'c']` |
| apply to argument tuples | `list(starmap(pow, [(2, 3), (3, 2)]))` | `[8, 9]` |
| prefix while a test holds | `list(takewhile(lambda x: x < 3, [1, 2, 5, 1]))` | `[1, 2]` |

`groupby` only groups **consecutive** equal keys: sort by the same key first if you want global groups.

## functools

```python
@cache                                         # unbounded memo; arguments must be hashable (tuples, not lists)
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

fib(80)                                        # -> 23416728348467685
fib.cache_info().currsize                      # -> 81
fib.cache_clear()                              # reset between test cases

@lru_cache(maxsize=128)                        # bounded: evicts the least recently used results
def square(n: int) -> int:
    return n * n

reduce(operator.mul, [1, 2, 3, 4], 1)          # -> 24  (math.prod does the same)
parse_binary = partial(int, base=2)
parse_binary("101")                            # -> 5
```

Memoising a nested function that closes over the input is a clean pattern: the cache dies with the call.

## Strings

| Want | Code | Result |
|---|---|---|
| split on a separator (keeps empties) | `"a,b,,c".split(",")` | `['a', 'b', '', 'c']` |
| split on any whitespace | `"  a  b ".split()` | `['a', 'b']` |
| split once, from the right | `"a/b/c".rsplit("/", 1)` | `['a/b', 'c']` |
| split around the first separator | `"key=val=x".partition("=")` | `('key', '=', 'val=x')` |
| join (items must be `str`) | `",".join(map(str, [1, 2]))` | `'1,2'` |
| trim | `"xxhixx".strip("x")` | `'hi'` |
| find (no exception) | `"abc".find("z")` | `-1` |
| count non-overlapping matches | `"banana".count("an")` | `2` |
| replace the first match only | `"banana".replace("a", "o", 1)` | `'bonana'` |
| prefix test against several | `"python".startswith(("py", "ja"))` | `True` |
| drop a prefix | `"test_add".removeprefix("test_")` | `'add'` |
| character classes | `"a1".isalnum(), "12".isdigit(), " ".isspace()` | `(True, True, True)` |
| title / swap case | `"hello world".title()` | `'Hello World'` |
| pad | `"7".zfill(3)` | `'007'` |
| map characters | `"abc".translate(str.maketrans("ab", "xy"))` | `'xyc'` |
| lines | `"l1\nl2".splitlines()` | `['l1', 'l2']` |
| regex: all words | `re.findall(r"[a-z']+", "It's a dog's life".lower())` | `["it's", 'a', "dog's", 'life']` |
| regex: collapse whitespace | `re.sub(r"\s+", " ", "a   b\tc")` | `'a b c'` |
| regex: groups | `re.match(r"(\w+)@(\w+)", "ann@lab").groups()` | `('ann', 'lab')` |
| fixed decimals | `f"{3.14159:.2f}"` | `'3.14'` |
| thousands separator | `f"{1234567:,}"` | `'1,234,567'` |
| align / pad | `f"{'ab':>5}\|{'ab':<4}\|"` | `'   ab\|ab  \|'` |
| zero-padded binary | `f"{5:08b}"` | `'00000101'` |
| percentage | `f"{0.256:.1%}"` | `'25.6%'` |
| debug print | `(lambda x: f"{x=}")(3)` | `'x=3'` |

Strings are immutable: `s[0] = "x"` raises `TypeError`. Build a list of pieces and `"".join` them once; `+=` in a
loop is O(n^2) in the worst case.

## Numbers and bits

| Fact | Code | Result |
|---|---|---|
| `//` floors towards minus infinity | `-7 // 2` | `-4` |
| truncate towards zero instead | `int(-7 / 2)` | `-3` |
| `%` takes the sign of the divisor | `-7 % 3` | `2` |
| quotient and remainder | `divmod(17, 5)` | `(3, 2)` |
| modular power / inverse | `pow(2, 10, 1000), pow(3, -1, 7)` | `(24, 5)` |
| gcd, lcm | `math.gcd(12, 18), math.lcm(4, 6)` | `(6, 12)` |
| n choose k | `math.comb(5, 2)` | `10` |
| round half to even | `round(2.5), round(3.5)` | `(2, 4)` |
| float equality | `0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3)` | `(False, True)` |
| ints never overflow | `2 ** 70` | `1180591620717411303424` |
| popcount, bit length | `(13).bit_count(), (13).bit_length()` | `(3, 4)` |
| lowest set bit / clear it | `12 & -12, 12 & (12 - 1)` | `(4, 8)` |
| test, set, clear, flip bit i | `5 >> 2 & 1, 5 \| 1 << 1, 5 & ~(1 << 2), 5 ^ 1 << 0` | `(1, 7, 1, 4)` |
| bases | `bin(10), hex(255), int("ff", 16)` | `('0b1010', '0xff', 255)` |
| infinity | `math.inf > 10 ** 300` | `True` |

## Grids

```python
grid = [[1, 2, 3], [4, 5, 6]]
R, C = len(grid), len(grid[0])
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

def neighbours(r: int, c: int):
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C:           # chained comparison
            yield nr, nc

sorted(neighbours(0, 0))                          # -> [(0, 1), (1, 0)]
[list(row) for row in zip(*grid[::-1])]           # -> [[4, 1], [5, 2], [6, 3]]  rotate clockwise
[list(row) for row in zip(*grid)][::-1]           # -> [[3, 6], [2, 5], [1, 4]]  rotate counter-clockwise
copy_ = [row[:] for row in grid]; copy_[0][0] = 0; grid[0][0]   # -> 1  rows copied, not shared
bad = [[0] * 2] * 2; bad[0][0] = 1; bad           # -> [[1, 0], [1, 0]]  one row object, twice
```

## Recursion

```python
tree = {"a": ["b", "c"], "b": ["d"]}

def depth(root: str) -> int:
    best = 0
    def dfs(node: str, level: int) -> None:
        nonlocal best                             # REBINDING an outer name needs nonlocal; mutating a list does not
        best = max(best, level)
        for child in tree.get(node, []):
            dfs(child, level + 1)
    dfs(root, 1)
    return best

depth("a")                                        # -> 3

def depth_iterative(root: str) -> int:            # explicit stack: no recursion limit on deep inputs
    best, stack = 0, [(root, 1)]
    while stack:
        node, level = stack.pop()
        best = max(best, level)
        stack.extend((child, level + 1) for child in tree.get(node, []))
    return best

depth_iterative("a")                              # -> 3
sys.getrecursionlimit() >= 1000                   # -> True  raise it with sys.setrecursionlimit(10_000)
```

## Classes in five minutes (py14, practical engineering track)

```python
@dataclass(order=True)                 # order=True compares by the fields, in order: heap- and sort-friendly
class Task:
    priority: int
    name: str = field(compare=False)
    tags: list[str] = field(default_factory=list, compare=False)   # never tags: list = []

Task(1, "b") < Task(2, "a"), Task(1, "x") == Task(1, "y")          # -> (True, True)

@dataclass(frozen=True)                # immutable and hashable: usable as a dict key
class Cell:
    r: int
    c: int

{Cell(0, 1): "wall"}[Cell(0, 1)]       # -> 'wall'

class Matrix:
    def __init__(self, rows: list[list[float]]) -> None:
        self._rows = [r[:] for r in rows]

    @classmethod
    def zeros(cls, n: int, m: int) -> Matrix:      # alternative constructor
        return cls([[0.0] * m for _ in range(n)])

    @property
    def shape(self) -> tuple[int, int]:            # read like an attribute: m.shape
        return len(self._rows), len(self._rows[0])

    def __getitem__(self, ij: tuple[int, int]) -> float:
        i, j = ij
        return self._rows[i][j]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Matrix):
            return NotImplemented          # lets Python try the other side; do not return False
        return self._rows == other._rows   # defining __eq__ without __hash__ makes instances unhashable

    def __repr__(self) -> str:
        return f"Matrix({self._rows!r})"

Matrix.zeros(2, 3).shape, Matrix([[1, 2]])[0, 1]   # -> ((2, 3), 2)
Matrix([[1]]) == Matrix([[1]]), Matrix([[1]])      # -> (True, Matrix([[1]]))
```

Dunders worth knowing: `__len__`, `__iter__` (can be a generator), `__contains__`, `__lt__` (makes objects heap-
and sort-friendly), `__add__` / `__radd__`, `__matmul__` (`@`), `__call__`, `__enter__` / `__exit__`, `__hash__`.

## Exceptions and context managers

```python
class InsufficientFunds(Exception):
    """Raised when a withdrawal exceeds the balance."""

def withdraw(balance: int, amount: int) -> int:
    if amount > balance:
        raise InsufficientFunds(f"balance {balance} < {amount}")
    return balance - amount

try:
    withdraw(10, 50)
except (InsufficientFunds, ValueError) as exc:   # catch specific types, never a bare except:
    outcome = f"refused: {exc}"
else:
    outcome = "ok"                             # only when nothing was raised
finally:
    pass                                       # always runs: release locks, close files

outcome                                        # -> 'refused: balance 10 < 50'
```

```python
from contextlib import contextmanager

@contextmanager
def transaction(store: dict):                  # pe01-style rollback
    snapshot = dict(store)
    try:
        yield store
    except Exception:
        store.clear()
        store.update(snapshot)                 # roll back, then re-raise
        raise

store = {"x": 1}
try:
    with transaction(store) as tx:
        tx["x"] = 2
        raise KeyError("boom")
except KeyError:
    pass
store                                          # -> {'x': 1}
```

```python
def retry(fn, attempts: int = 3, base_delay: float = 0.0):   # pe04-style retries with exponential back-off
    for i in range(attempts):
        try:
            return fn()
        except ConnectionError:
            if i == attempts - 1:
                raise                          # out of attempts: re-raise the last error
            time.sleep(base_delay * 2 ** i)

calls = []
def flaky() -> str:
    calls.append(1)
    if len(calls) < 3:
        raise ConnectionError("try again")
    return "ok"

retry(flaky), len(calls)                       # -> ('ok', 3)
```

## Concurrency (practical engineering rounds)

```python
counter = 0
lock = threading.Lock()

def work(n: int) -> None:
    global counter                             # rebinding a module-level name needs global
    for _ in range(n):
        with lock:                             # released even if the body raises
            counter += 1

threads = [threading.Thread(target=work, args=(1000,)) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
counter                                        # -> 4000
```

```python
ready = threading.Condition()
inbox: list[str] = []

def consumer(out: list[str]) -> None:
    with ready:
        ready.wait_for(lambda: inbox, timeout=1.0)   # re-checks the predicate after every wake-up
        out.append(inbox.pop())

got: list[str] = []
t = threading.Thread(target=consumer, args=(got,)); t.start()
with ready:
    inbox.append("job")
    ready.notify()
t.join(); got                                  # -> ['job']
```

```python
q = queue.Queue(maxsize=10)                    # already thread-safe: put / get(timeout=...) / task_done / join
q.put(1); q.get()                              # -> 1

def fetch(url: str) -> int:
    time.sleep(0.01)                           # stands in for network I/O
    return len(url)

with ThreadPoolExecutor(max_workers=4) as pool:
    futures = {pool.submit(fetch, url): url for url in ["a.com", "bb.org"]}
    sizes = {futures[f]: f.result() for f in as_completed(futures)}   # result() re-raises worker errors
sizes                                          # -> {'a.com': 5, 'bb.org': 6}

start = time.monotonic()                       # for durations and timeouts; time.time() can jump
time.monotonic() - start < 1.0                 # -> True
```

## Newer syntax (3.10 to 3.12)

```python
def describe(token) -> str:                    # structural pattern matching (pe11-style parsers)
    match token:
        case {"type": "num", "value": v}:
            return f"number {v}"
        case [first, *_]:
            return f"list starting with {first}"
        case str() as name if name.isidentifier():
            return f"name {name}"
        case _:
            return "other"

describe({"type": "num", "value": 3}), describe([1, 2]), describe("x1"), describe(4.5)   # -> ('number 3', 'list starting with 1', 'name x1', 'other')
list(zip("ab", [1, 2], strict=True))           # -> [('a', 1), ('b', 2)]  strict raises on a length mismatch
data = [3, 1, 4, 1]
if (n := len(data)) > 3:                       # walrus: assign inside a condition
    size_note = f"{n} items"
size_note                                      # -> '4 items'
```

`X | None` instead of `Optional[X]`, `list[int]` instead of `List[int]`, `itertools.pairwise` (3.10),
`itertools.batched` (3.12), `int.bit_count` (3.10), `str.removeprefix` (3.9), `math.lcm` (3.9).

## Type hints you will type

```python
from collections.abc import Callable, Iterable, Iterator

def top_k(xs: list[int], k: int, key: Callable[[int], int] | None = None) -> list[int]:
    return heapq.nlargest(k, xs, key=key)

def evens(limit: int) -> Iterator[int]:
    yield from range(0, limit, 2)

def total(values: Iterable[float]) -> float:
    return sum(values)

Grid = list[list[int]]                         # type alias
top_k([3, 1, 2], 2), list(evens(5)), total((0.5, 1.5))   # -> ([3, 2], [0, 2, 4], 2.0)
```

## Debugging in an interview

| Want | How |
|---|---|
| print a name and its value | `print(f"{x=}, {len(stack)=}")` |
| pretty-print nested data | `from pprint import pp; pp(obj)` |
| stop and inspect | `breakpoint()`, then `p expr`, `n` (next), `s` (step in), `c` (continue), `q` (quit) |
| check an assumption | `assert lo <= hi, (lo, hi)` (the message shows the values) |
| time two versions | `timeit.timeit(lambda: f(data), number=100)` |
| see the full traceback in a handler | `import traceback; traceback.print_exc()` |
| find the failing input | shrink it: halve the input until the bug disappears, keep the last failing half |

## Pitfalls that cost minutes

| Bug | Symptom | Fix |
|---|---|---|
| `def f(acc=[])` | state leaks between calls | `acc=None`, then `acc = [] if acc is None else acc` |
| `[[0] * C] * R`, `dict.fromkeys(keys, [])` | writing one row (or value) changes all of them | a comprehension per row / value |
| `xs = xs.sort()` | `xs` is `None` | `xs.sort()` or `xs = sorted(xs)` |
| removing from a list while iterating it | skipped items | build a new list, or iterate over a copy |
| `for k in d: del d[k]` | `RuntimeError: dictionary changed size` | `for k in list(d):` |
| `lambda: i` inside a loop | every lambda sees the last `i` | `lambda i=i: i` |
| `x is 5`, `s is "a"` | works by accident, then does not | `==` for values, `is` only for `None` |
| `(1)` meant as a tuple | it is the int 1 | `(1,)` |
| reusing a generator or `zip` object | empty the second time | materialise with `list(...)` once |
| `-7 // 2` | `-4`, not `-3` | `int(-7 / 2)` to truncate |
| `0.1 + 0.2 == 0.3` | `False` | `math.isclose` |
| a list as a dict key or in a set | `TypeError: unhashable type` | `tuple(xs)` |
| shadowing `list`, `sum`, `max`, `min`, `id`, `input` | `'list' object is not callable` later | other names |
| `d[k]` on a missing key in a plain dict | `KeyError` | `d.get(k, default)` or `defaultdict` |
| assigning to a global or outer name inside a function | `UnboundLocalError` | `global` / `nonlocal`, or return the value |
| string concatenation in a loop | O(n^2) | collect pieces, `"".join` once |
| deep recursion | `RecursionError` | `sys.setrecursionlimit` or an explicit stack |
| `except:` or `except Exception: pass` | hides real bugs (even Ctrl+C with a bare `except:`) | catch the specific exception |
