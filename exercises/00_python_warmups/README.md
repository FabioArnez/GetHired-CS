# Python for interviews

A cheat sheet for the Python you use in live coding: which built-in structure to use and what each operation
costs, the idioms that keep solutions short, the pitfalls that cost people time, and how to read a traceback
or a failing test. The exercises in this folder (py01 to py14) drill each part.

```bash
python gym.py start py01     # read the problem, start the clock
python gym.py test py01      # run the tests on your attempt
python gym.py hint py01      # one hint at a time
```

Work through them in order. Each takes 10 to 20 minutes. If you finish early, read the Notes
(`python gym.py solution py01`). Most of what you learn is in them.

| id | Title | Drills |
|---|---|---|
| py01 | Word Frequencies | `Counter`, `re.findall`, sort keys with a tie-break |
| py02 | Group Records by Key | `defaultdict(list)`, deterministic output |
| py03 | Flatten Nested Lists | recursion, generators, `yield from` |
| py04 | Running Totals and Pairwise Differences | `accumulate`, `pairwise`, `enumerate` |
| py05 | k Smallest and Merging Sorted Streams | `heapq`, tuples as priorities |
| py06 | Binary Search with bisect | `bisect_left` / `bisect_right` |
| py07 | String Toolkit | `split`, `join`, slicing, `groupby` |
| py08 | Sorting Records with Keys | dataclasses, multi-key sorts, stability |
| py09 | Batching Iterator | `iter` + `islice`, lazy generators, ceiling division |
| py10 | Grid Helpers | 2-D lists without aliasing, `zip(*grid)` |
| py11 | Memoisation with functools.cache | `@cache`, closures, recursion depth |
| py12 | Deques and Streaming Windows | `deque`, O(1) running statistics |
| py13 | Complexity Detective | spotting hidden O(n) operations |
| py14 | A Small Matrix Class | dunder methods, `NotImplemented`, `@property`, `@classmethod` |

---

## 1. Built-in data structures and what they cost

Average-case costs in CPython. n is the size of the container.

### list: a dynamic array

| Operation | Cost | Note |
|---|---|---|
| `xs[i]`, `xs[i] = v`, `len(xs)` | O(1) | |
| `xs.append(v)`, `xs.pop()` | O(1) amortised | at the END only |
| `xs.pop(0)`, `xs.insert(0, v)`, `xs.pop(i)`, `xs.insert(i, v)` | O(n) | shifts everything after i. Use a `deque` for a queue |
| `v in xs`, `xs.index(v)`, `xs.count(v)`, `xs.remove(v)` | O(n) | linear scan. Use a `set` for membership |
| `xs[a:b]` | O(b - a) | **slicing copies**; `xs[1:]` inside a loop gives O(n²) |
| `xs.extend(ys)`, `xs + ys` | O(len(ys)), O(len(xs) + len(ys)) | `+` builds a new list |
| `xs.sort()`, `sorted(xs)` | O(n log n) | stable (Timsort); `sort` returns `None` |
| `min`, `max`, `sum`, `xs[::-1]`, `xs.reverse()` | O(n) | |

### dict and set: hash tables

| Operation | Cost | Note |
|---|---|---|
| `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get(k, default)` | O(1) | `d[k]` raises `KeyError` on a missing key, `d.get` does not |
| `s.add(x)`, `x in s`, `s.discard(x)`, `s.remove(x)` | O(1) | `remove` raises on a missing key, `discard` does not |
| `a \| b`, `a - b` | O(len(a) + len(b)) | |
| `a & b` | O(min(len(a), len(b))) | |
| iterating | O(n) | dicts keep **insertion order** (3.7+); sets have no order |

Keys and set elements must be **hashable**: ints, strings, tuples of hashables, `frozenset`. Lists, dicts and
sets are not (`TypeError: unhashable type: 'list'`). Convert with `tuple(xs)`. The worst case is O(n) per
operation (many collisions); in interviews quote the average and mention the caveat if asked.

### collections.deque: a double-ended queue

| Operation | Cost | Note |
|---|---|---|
| `append`, `appendleft`, `pop`, `popleft` | O(1) | the right queue for BFS and sliding windows |
| `d[0]`, `d[-1]` | O(1) | |
| `d[i]` in the middle | O(n) | not a list replacement for random access |
| `deque(maxlen=k)` | | appending to a full deque silently drops from the other end |

### heapq: a binary min-heap on a plain list

| Operation | Cost | Note |
|---|---|---|
| `heapq.heapify(xs)` | O(n) | in place |
| `heapq.heappush(h, x)`, `heapq.heappop(h)` | O(log n) | pop returns the smallest |
| `h[0]` | O(1) | peek at the smallest. Only `h[0]` is guaranteed; the rest is not sorted |
| `heapq.heapreplace(h, x)`, `heapq.heappushpop(h, x)` | O(log n) | pop+push / push+pop in one step |
| `heapq.nsmallest(k, it, key=)`, `heapq.nlargest(k, it, key=)` | O(n log k) | |
| `heapq.merge(*sorted_iterables)` | O(N log k) | lazy k-way merge |

No max-heap: push `-x`, or `(-priority, tie_breaker, item)`. Tuples compare element by element, so put a unique
counter second if items themselves are not comparable.

### bisect: binary search on a sorted list

| Operation | Cost | Returns |
|---|---|---|
| `bisect.bisect_left(a, x)` | O(log n) | number of elements `< x` (first index with `a[i] >= x`) |
| `bisect.bisect_right(a, x)` | O(log n) | number of elements `<= x` (first index with `a[i] > x`) |
| `bisect.insort(a, x)` | O(n) | the search is O(log n) but inserting shifts the list |

`key=` is supported since 3.10: `bisect_left(records, t, key=lambda r: r.time)`.

### collections.Counter, defaultdict, OrderedDict

| Tool | Cost | Know this |
|---|---|---|
| `Counter(iterable)` | O(n) | `c[missing] == 0` (no KeyError); `c1 + c2`, `c1 - c2` (drops counts <= 0) |
| `c.most_common(k)` | O(n log k) | **equal counts come out in first-seen order**, not alphabetical |
| `defaultdict(list)` / `(int)` / `(set)` | as dict | `d[missing]` **inserts** the default. Reading a key can change the dict |
| `OrderedDict.move_to_end(k)`, `popitem(last=False)` | O(1) | an LRU cache in ten lines |

A plain dict also keeps order; `next(iter(d))` is the oldest key and `d[k] = d.pop(k)` moves k to the end.

### str: immutable

`s[i]` and `len(s)` are O(1). Every "modification" (`s + t`, `s.replace`, `s.lower()`, `s[::-1]`) builds a
**new** string in O(n). Build strings from parts with `"".join(parts)`, which is O(total length).

---

## 2. Idioms that keep solutions short

```python
for i, x in enumerate(xs):              # index and value; enumerate(xs, start=1) for 1-based
for a, b in zip(xs, ys):                # parallel iteration; stops at the shorter one
for prev, cur in zip(xs, xs[1:]):       # neighbours; itertools.pairwise(xs) avoids the copy
cols = list(zip(*grid))                 # transpose (columns come out as tuples)

sorted(runs, key=lambda r: (-r.score, r.name))   # score descending, then name ascending
sorted(words, key=len, reverse=True)             # reverse=True keeps the sort stable
max(items, key=lambda kv: kv[1], default=None)   # argmax by key; default for empty input

squares = [x * x for x in xs if x > 0]            # list comprehension with a filter
index = {w: i for i, w in enumerate(words)}       # dict comprehension
seen = {x % 7 for x in xs}                        # set comprehension
total = sum(x * x for x in xs)                    # generator expression: no intermediate list
pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]   # nested: outer loop first

a, b = b, a                              # swap
first, *rest = xs                        # extended unpacking
for i, (x, y) in enumerate(points):      # nested unpacking
q, r = divmod(17, 5)                     # (3, 2)

any(x < 0 for x in xs)                   # short-circuits on the first True
all(len(r) == n for r in rows)           # short-circuits on the first False

f"{acc:.3f}  {n:,}  {name!r}  {x=}"      # 0.931  1,000,000  'vit'  x=42 (the = form is for debugging)
f"{label:>8}|{value:<6}|"                # right / left alignment

while batch := list(islice(it, n)):      # walrus: assign inside the condition (3.8+)
INF = float("inf")                       # neutral element for min
```

Worth knowing by heart from `itertools`: `accumulate`, `pairwise`, `groupby` (merges only ADJACENT equal keys),
`islice`, `chain.from_iterable`, `product`, `permutations`, `combinations`. From `functools`: `cache`,
`cmp_to_key`, `reduce`. From `math`: `inf`, `comb`, `gcd`, `isclose`, `prod`.

---

## 3. Classic pitfalls

**Mutable default arguments.** The default is created once, when the function is defined, and shared by
every call.

```python
def add(x, acc=[]):          # BUG
    acc.append(x)
    return acc
add(1); add(2)               # -> [1, 2]  (same list both times)

def add(x, acc=None):        # fix
    if acc is None:
        acc = []
    acc.append(x)
    return acc
```

**`[[0] * n] * m` aliasing.** The outer `*` repeats a reference to one row.

```python
g = [[0] * 3] * 2
g[0][0] = 1                  # g == [[1, 0, 0], [1, 0, 0]]  (both "rows" are the same object)
g = [[0] * 3 for _ in range(2)]   # fix: a new row per iteration
```

**Shallow vs deep copy.**

```python
b = a                        # no copy: two names, one list
b = a[:]                     # shallow copy (also list(a), a.copy()): new outer list, SAME inner objects
b = copy.deepcopy(a)         # recursive copy: needed for nested lists you will mutate
```

**Recursion limit.** CPython allows about 1000 nested calls (`sys.getrecursionlimit()`). A DFS on a path of
10^4 nodes raises `RecursionError`. Options: an explicit stack (iterative DFS), bottom-up DP, or
`sys.setrecursionlimit(10**6)` (fine in interviews for moderate depths; very deep recursion can still crash
the interpreter).

**Integer vs float division.**

```python
7 / 2 == 3.5         # true division always gives a float
7 // 2 == 3          # floor division
-7 // 2 == -4        # floors toward minus infinity (C and Java truncate to -3)
int(-3.5) == -3      # int() truncates toward zero
-7 % 3 == 2          # the result has the sign of the divisor
(a + b - 1) // b     # ceil(a / b) for positive ints, exact for any size
round(2.5) == 2      # round half to even ("banker's rounding")
0.1 + 0.2 == 0.3     # False: compare floats with math.isclose
float(10**18 + 1) == float(10**18)   # True: floats have ~16 significant digits, ints are exact
```

**Modifying a list while iterating over it.** Removing items shifts the rest, so the loop skips elements.

```python
xs = [1, 2, 2, 3]
for x in xs:
    if x == 2:
        xs.remove(x)         # xs ends as [1, 2, 3]: the second 2 was skipped
xs = [x for x in xs if x != 2]   # fix: build a new list
```

Dicts and sets raise `RuntimeError: dictionary changed size during iteration`; iterate over `list(d)`.

**Also common under pressure**

- `result = xs.sort()` sets `result` to `None`. `sort` works in place; `sorted` returns a new list.
- `is` checks identity, `==` checks equality. Use `is` only for `None`.
- Naming a variable `list`, `dict`, `sum`, `max`, `min`, `id` or `input` hides the built-in for the rest of the scope.
- Closures capture variables, not values: `[lambda: i for i in range(3)]` all return 2. Use `lambda i=i: i`.
- `"a  b".split(" ")` gives `['a', '', 'b']`; `split()` with no argument handles any run of whitespace.

---

## 4. Reading a traceback

```text
Traceback (most recent call last):
  File ".../tb.py", line 8, in <module>
    main()
  File ".../tb.py", line 6, in main
    print(top_k({"a": 2, "b": 1}, 1))
  File ".../tb.py", line 2, in top_k
    ranked = sorted(counts.items(), key=lambda kv: -kv[0])
                                                   ^^^^^^
TypeError: bad operand type for unary -: 'str'
```

1. **Read the last line first.** The exception type and message say what went wrong: here, negating a string.
2. **Then the frame just above it.** That is where it happened (file, line, code). Python 3.11+ underlines the
   exact expression with `^^^`.
3. **Walk up** only if you need to know how you got there. Frames above are the callers, most recent at the
   bottom. Find the lowest frame that is in *your* code; frames inside the standard library are rarely the bug.

Here the key reads `kv[0]` (the word) where the count `kv[1]` was intended.

| Exception | Usual cause |
|---|---|
| `IndexError: list index out of range` | off-by-one, empty input, `xs[i + 1]` on the last element |
| `KeyError: 'x'` | `d[k]` on a missing key: use `d.get(k)`, `k in d`, or a `defaultdict` |
| `TypeError: 'NoneType' object is not subscriptable` | a function returned `None`: missing `return`, or `x = xs.sort()` |
| `TypeError: unhashable type: 'list'` | a list used as a dict key or set element: use a tuple |
| `TypeError: '<' not supported between ...` | sorting or heap-pushing mixed or non-comparable items: add a tie-breaker |
| `UnboundLocalError` | assigning to a name inside a function makes it local everywhere in that function; use `nonlocal` in a closure |
| `RecursionError` | missing or unreachable base case, or genuinely deep recursion |
| `NotImplementedError` | you are running the untouched stub: replace the `raise NotImplementedError` |

---

## 5. Reading a pytest failure

`python gym.py test py01` runs the tests on your file. A failure looks like this:

```text
_______________________ test_top_k_ties_are_alphabetical _______________________
tests/00_python_warmups/test_py01_word_frequencies.py:56: in test_top_k_ties_are_alphabetical
    assert got == [("a", 1), ("b", 1)], (
E   AssertionError: got [('b', 1), ('a', 1)]: equal counts must be ordered alphabetically (Counter.most_common keeps first-seen order instead)
E   assert [('b', 1), ('a', 1)] == [('a', 1), ('b', 1)]
E     At index 0 diff: ('b', 1) != ('a', 1)
=========================== short test summary info ============================
FAILED tests/00_python_warmups/test_py01_word_frequencies.py::test_top_k_ties_are_alphabetical
3 failed, 4 passed in 0.02s
```

- **The test name** tells you which behaviour is being checked (`ties_are_alphabetical`).
- **The `E` lines** are the evidence. The first is the test's own message (expected vs got, and on which
  input). pytest then shows both sides of the `==` (left: your result, right: the expected value) and the
  first difference.
- **Start with the first failing test.** One bug often breaks several tests; fix it and rerun.
- **Reproduce it by hand.** Copy the failing input into a REPL: `python -i exercises/00_python_warmups/py01_word_frequencies.py`,
  then call your function. Faster than guessing.
- **More detail**: `python gym.py test py01 -v` shows full tracebacks and full diffs.
- **Print debugging** works: pytest shows your `print` output under "Captured stdout" for failing tests.
- **A debugger**: put `breakpoint()` in your code and rerun; at the `(Pdb)` prompt use `p expr` (print),
  `n` (next line), `s` (step into), `c` (continue), `l` (list code), `q` (quit).
- **A test that "hangs"** is usually an infinite loop (a pointer that never moves) or an exponential
  recursion (a missing cache). Press Ctrl-C: the traceback shows where it was stuck.
- **A timing failure** ("took 3.2 s ... O(n) takes ~5 ms") means the answer is right but the complexity is
  not. Look for a hidden O(n) operation inside a loop (section 1 and py13).
