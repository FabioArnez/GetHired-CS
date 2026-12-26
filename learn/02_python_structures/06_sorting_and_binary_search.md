+++
id = "pyds6"
title = "Sorting and binary search"
minutes = 45
tier = "core"
requires = ["cost1", "pyds1"]
leads_to = ["py08", "py06"]
summary = "Sort by any rule, use 'sort first, then one pass', and find a position in a sorted list in O(log n)."
+++

**After this lesson you can** sort by any rule with `sorted` and `key=`, replace a nested loop by "sort first,
then one pass", and write a binary search that finds a position in a sorted list in O(log n) without an
off-by-one error.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
What does this print?

```python
nums = [3, 1, 2]
a = sorted(nums)
b = nums.sort()
print(a, b, nums)
```

`sorted(nums)` builds a new sorted list and leaves `nums` alone, so `a` is `[1, 2, 3]`. `nums.sort()` rearranges
`nums` itself and returns `None`, so `b` is `None` and `nums` is now `[1, 2, 3]`. Expecting `b` to be a list is
the classic mistake.
:::

## Two ways to sort, and the price of sorting

| | `sorted(x)` | `x.sort()` |
|---|---|---|
| returns | a new sorted list | `None` |
| the original | unchanged | rearranged in place |
| works on | anything you can loop over: a list, a tuple, a string, a set | lists only |

The bug to know by sight is `nums = nums.sort()`. It sorts the list and then replaces the name `nums` by `None`.
The error appears later and somewhere else, for example as `TypeError: 'NoneType' object is not subscriptable`.
A good habit: use `sorted` unless you mean to change the list that the caller gave you.

**The price.** Sorting n items costs **O(n log n)** time. That is the number to remember. It is more than one
pass over the data, and far less than comparing every item with every other:

| n | one pass: n | sorting: about n × log₂ n | all pairs: n² |
|---|---|---|---|
| 1 000 | 1 000 | 10 000 | 1 000 000 |
| 1 000 000 | 1 000 000 | 20 000 000 | 1 000 000 000 000 |

A reminder: log₂ n is the number of times you can halve n before you reach 1, about 10 for a thousand and about
20 for a million. `sorted` also builds a new list, so it uses O(n) extra memory.

## Sorting by your own rule

Without instructions, numbers are sorted from small to large and strings in dictionary order (with every
capital letter before every small letter). To sort by something else, pass `key=`: a function that is called
once on each item. The items are then put in the order of the values that the function returns.

```python
words = ["pear", "fig", "banana", "kiwi"]
by_length = sorted(words, key=len)                   # ['fig', 'pear', 'kiwi', 'banana']
longest_first = sorted(words, key=len, reverse=True) # ['banana', 'pear', 'kiwi', 'fig']
```

A key is often written as a `lambda`, a small function without a name: `lambda w: (len(w), w)` takes a word
`w` and returns a tuple of its length and the word itself.

Four things to know about keys:

- **`reverse=True`** gives the largest key first.
- **Equal keys keep their order.** Python's sort is **stable**: two items with the same key come out in the
  order in which they went in. Look at `by_length` above. `pear` and `kiwi` both have length 4, and `pear` stays
  in front because it was in front in `words`. Ties are not sorted alphabetically unless the key asks for it.
  This holds with `reverse=True` as well: `pear` is still in front of `kiwi` in `longest_first`.
- **Several rules at once: return a tuple.** Python compares tuples element by element: the first elements
  decide, and only when they are equal does it look at the second elements. So the key `(len(w), w)` sorts by
  length and settles ties between words of equal length alphabetically.
- **One rule downwards, another upwards: negate the number.** `reverse=True` would turn round every rule in the
  tuple. To turn round only a numeric rule, negate it inside the key: `(-len(w), w)` puts the longest words
  first and still settles ties from a to z.

```python
words = ["pear", "fig", "banana", "kiwi"]
short_first = sorted(words, key=lambda w: (len(w), w))    # ['fig', 'kiwi', 'pear', 'banana']
long_first = sorted(words, key=lambda w: (-len(w), w))    # ['banana', 'kiwi', 'pear', 'fig']
```

::: predict
What do these two lines print? Look closely at the words that have the same length.

```python
words = ["pear", "nut", "kiwi", "fig"]
print(sorted(words, key=len))
print(sorted(words, key=lambda w: (-len(w), w)))
```

The first sort compares lengths and nothing else. `nut` and `fig` tie, and so do `pear` and `kiwi`. The sort is
stable, so each pair keeps the order it had in `words`. If you wrote `['fig', 'nut', 'kiwi', 'pear']`, you
assumed that ties are settled alphabetically, and they are not. The second key is a tuple: `-len(w)` puts the
longest words first, and the word itself settles ties, alphabetically this time because the key asks for it.
:::

## Sort first, then one pass

Sorting is also a way to prepare data for a simpler algorithm. Many questions are about pairs of items: which
two are closest, do any two clash. On unsorted data they need two nested loops, because any two items could be
the pair. After sorting, the items that matter to each other are neighbours, and one pass over neighbours is
enough. The move has two parts:

1. **Sort.** O(n log n).
2. **One pass over neighbours.** O(n).

A worked example. *Return the smallest difference between any two values of `nums`, which has at least two
values.*

The slow way compares every pair: O(n²). The cost lesson counted those pairs: there are n × (n - 1) / 2 of
them. Now think about the sorted order. The two closest values must end up next to each other: if a third value
lay between them, it would be at least as close to each of them as they are to each other. So only the n - 1
pairs of neighbours need a look.

```python
def closest_gap(nums):
    ordered = sorted(nums)                              # 1. sort
    best = ordered[1] - ordered[0]
    for i in range(2, len(ordered)):                    # 2. one pass over neighbours
        best = min(best, ordered[i] - ordered[i - 1])
    return best
```

On `[30, 5, 19, 12, 22]`, which sorts to `[5, 12, 19, 22, 30]`:

| neighbours | gap | `best` afterwards |
|---|---|---|
| 5 and 12 | 7 | 7 |
| 12 and 19 | 7 | 7 |
| 19 and 22 | 3 | 3 |
| 22 and 30 | 8 | 3 |

**What it costs.** O(n log n) for the sort plus O(n) for the pass. When two costs are added, the larger one is
the total: **O(n log n)**. In an interview, say "the sort dominates".

Run both versions. Then change `2000` to `4000` and run again: the slow one takes about four times as long, the
fast one a little more than twice.

```python run
import random
import time

def closest_gap_slow(nums):
    best = abs(nums[0] - nums[1])
    for j in range(len(nums)):
        for i in range(j):
            best = min(best, abs(nums[i] - nums[j]))
    return best

def closest_gap(nums):
    ordered = sorted(nums)
    best = ordered[1] - ordered[0]
    for i in range(2, len(ordered)):
        best = min(best, ordered[i] - ordered[i - 1])
    return best

rng = random.Random(1)
nums = [rng.randrange(10**9) for _ in range(2000)]
for f in (closest_gap_slow, closest_gap):
    start = time.perf_counter()
    answer = f(nums)
    print(f"{f.__name__}: answer {answer} in {(time.perf_counter() - start) * 1000:.2f} ms")
```

::: quiz
This function sorts and then makes one pass. What is its time complexity for a list of n numbers?

```python
def closest_gap(nums):
    ordered = sorted(nums)
    best = ordered[1] - ordered[0]
    for i in range(2, len(ordered)):
        best = min(best, ordered[i] - ordered[i - 1])
    return best
```

- [ ] O(n): there is only one loop :: The loop is O(n), but it is not the only work. Count the cost of the line before it as well.
- [x] O(n log n): the sort costs more than the pass :: Right. `sorted` is O(n log n) and the loop is O(n). When two costs are added, the larger one is the total.
- [ ] O(n² log n): a sort and a loop multiply :: Costs multiply when one piece of work is repeated inside another. Here the sort runs once and the loop runs after it, so the two costs are added.
- [ ] O(n²): the closest pair can only be found by comparing all pairs :: That is the cost without sorting. In sorted order the two closest values are neighbours, so only n - 1 pairs are compared.
:::

## Binary search: halve the range

Sorting buys a second thing: fast search. A reminder from the list lesson: `x in nums` looks at the items of a
list one by one, O(n). In a sorted list you can do what you do with a printed dictionary: open it in the
middle, see whether your word comes before or after that page, and forget the other half. Every look halves
what is left, so n items need about log₂ n looks: 20 for a million items.

The version worth learning by heart answers a question that is a little more general than "is it there?":
**what is the first position whose value is greater than or equal to `target`?** If the target is in the list,
that is where it is. If it is not, that is where it would have to be inserted. If every value is smaller than
the target, the answer is `len(nums)`, one position past the end.

It has five steps:

1. **Set the range.** `lo, hi = 0, len(nums)`. The answer is one of the positions from `lo` to `hi`, both
   included. `hi` starts at `len(nums)` and not at `len(nums) - 1`, because "one past the end" is a possible
   answer.
2. **Loop while more than one answer is possible.** `while lo < hi`.
3. **Look at the middle.** `mid = (lo + hi) // 2`. Inside the loop `mid` is at least `lo` and smaller than `hi`,
   so it is always a valid index.
4. **Throw away a half.** If `nums[mid] < target`, then `mid` and everything to its left are too small:
   `lo = mid + 1`. Otherwise `mid` could be the answer, so keep it: `hi = mid`.
5. **Return `lo`.** The loop ends when `lo == hi`: one position is left, and it is the answer.

```python
def first_at_least(nums, target):
    lo, hi = 0, len(nums)           # 1. set the range
    while lo < hi:                  # 2. loop while more than one answer is possible
        mid = (lo + hi) // 2        # 3. look at the middle
        if nums[mid] < target:      # 4. throw away a half
            lo = mid + 1            #    mid is too small: the answer is to its right
        else:
            hi = mid                #    mid could be the answer: keep it
    return lo                       # 5. return lo
```

You will hear this called the **half-open** version: the values still to be looked at are those from index `lo`
up to, but not including, index `hi`.

Here is the loop on `nums = [2, 4, 4, 7, 9, 12, 15]` with `target = 9`, one row per round:

| round | `lo` | `hi` | `mid` | `nums[mid]` | decision |
|---|---|---|---|---|---|
| 1 | 0 | 7 | 3 | 7 | 7 < 9, so `lo = 4` |
| 2 | 4 | 7 | 5 | 12 | 12 is not < 9, so `hi = 5` |
| 3 | 4 | 5 | 4 | 9 | 9 is not < 9, so `hi = 4` |
| end | 4 | 4 | | | `lo == hi`: return 4 |

Three looks for seven items. Look at round 3: the search does not stop when it meets 9. It keeps narrowing until
one position is left. That is why it returns the first such position when values repeat: with `target = 4` it
returns 1, the first of the two 4s.

Now step through the same function on a list of eight values, twice: first with a target that is in the list
two times, then with a target that is larger than every value. The view shades the values that are still to be
looked at, from index `lo` up to, but not including, index `hi`, and dims the rest.

::: trace span=nums[lo:hi]
Each round moves one end of the shaded range, and the view asks where that end will be. Before the second
search starts, it also asks what the search will return.

```python
def first_at_least(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1  #? lo
        else:
            hi = mid  #? hi
    return lo

print(first_at_least([3, 5, 8, 8, 10, 14, 17, 20], 8))
place = first_at_least([3, 5, 8, 8, 10, 14, 17, 20], 25)  #? place
print(place)
```

The first search met an 8 in its second round and did not stop there: it kept narrowing until one position was
left, the first 8. In the second search every value was smaller than the target, so `lo` moved three times and
`hi` never moved. The result, 8, is `len(nums)`, one position past the end, which is why `hi` starts there.
:::

**What it costs.** Each round halves the range: **O(log n)** time and O(1) extra memory.

Run this to count the looks. `range(n)` stands in for the sorted list `[0, 1, ..., n - 1]` without storing it.
A thousand times more items cost ten more looks. Try other targets: the count hardly moves.

```python run
def looks_needed(n, target):
    nums = range(n)
    lo, hi, looks = 0, n, 0
    while lo < hi:
        mid = (lo + hi) // 2
        looks += 1
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo, looks

for n in (1_000, 1_000_000, 1_000_000_000):
    position, looks = looks_needed(n, n // 3)
    print(f"n = {n}: found position {position} in {looks} looks")
```

::: predict
Trace this binary search on paper with one row per round (`lo`, `hi`, `mid`). It returns the position, and also
the list of every `mid` it looked at. What is printed?

```python
def first_at_least(nums, target):
    lo, hi = 0, len(nums)
    mids = []
    while lo < hi:
        mid = (lo + hi) // 2
        mids.append(mid)
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo, mids

print(first_at_least([1, 3, 5, 7, 9, 11], 6))
```

Round 1: `lo, hi = 0, 6`, so `mid = 3`. The value 7 is not smaller than 6, so `hi = 3`. Round 2: `mid = 1`, the
value 3 is smaller than 6, so `lo = 2`. Round 3: `mid = 2`, the value 5 is smaller than 6, so `lo = 3`. Now
`lo == hi == 3`. The value 6 is not in the list, and position 3 (the value 7) is the first one that is at least
6: the place where 6 would be inserted.
:::

### The classic bugs

- **The range does not shrink.** Write `lo = mid` where it should be `lo = mid + 1`, and the loop can run for
  ever: when `hi` is `lo + 1`, `mid` equals `lo`, and `lo = mid` changes nothing. Every branch must make the
  range strictly smaller. `lo = mid + 1` does, because it steps past `mid`. `hi = mid` does, because `mid` is
  smaller than `hi`.
- **Off by one at the ends.** Start this loop with `hi = len(nums) - 1` and it can never answer `len(nums)`, so
  a target larger than every value gets a wrong position. Write `hi = mid - 1` and you throw away a position
  that could be the answer.

You will also meet another style, with `hi = len(nums) - 1`, `while lo <= hi` and `hi = mid - 1`. It is a
different set of choices that fit together. The bugs come from mixing the two sets.

::: quiz
This loop was meant to return the first position whose value is greater than or equal to `target`. It says
`lo = mid` where the correct version says `lo = mid + 1`. What happens on `search([1, 3], 3)`?

```python
def search(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid
        else:
            hi = mid
    return lo
```

- [ ] It returns 1, the correct position :: Trace it. Round 1: `mid` is 1, and the value 3 is not smaller than 3, so `hi` becomes 1. Round 2: `lo` is 0 and `hi` is 1. What is `mid`, and what does `lo = mid` change?
- [ ] It returns 0 :: The loop can only end when `lo` equals `hi`. Check whether `lo` ever moves once `lo` is 0 and `hi` is 1.
- [x] The loop never ends :: Right. With `lo = 0` and `hi = 1`, `mid` is 0. The value 1 is smaller than 3, so `lo = mid` sets `lo` to 0 again, and nothing changes from then on. `lo = mid + 1` is what makes the range shrink.
- [ ] It raises `IndexError` :: `mid` is always at least `lo` and smaller than `hi`, so it is a valid index. Nothing goes out of range. The trouble is that the range stops shrinking.
:::

## `bisect`: the library version

For a plain sorted list you do not have to write the loop. The `bisect` module has two versions of it, both
O(log n):

- `bisect.bisect_left(nums, x)` returns the first position whose value is **greater than or equal to** `x`. It
  is the loop you have just written.
- `bisect.bisect_right(nums, x)` returns the first position whose value is **greater than** `x`.

The two differ only when `x` is in the list. On `nums = [1, 3, 3, 3, 8]`:

| `x` | `bisect_left(nums, x)` | `bisect_right(nums, x)` | in words |
|---|---|---|---|
| 3, present three times | 1 | 4 | left: the position of the first 3. Right: the position just after the last 3 |
| 5, absent | 4 | 4 | both: the position where 5 would be inserted |
| 9, larger than every value | 5 | 5 | both: `len(nums)`, one past the end |
| 0, smaller than every value | 0 | 0 | both: the very front |

Neither function says whether `x` is present: both return a position, and it is up to you to look at what is
there. Neither checks that the list is sorted, either. On an unsorted list they return a meaningless position
and no error.

::: predict
`nums` is sorted. What do these three lines print?

```python
import bisect

nums = [10, 20, 20, 20, 30]
print(bisect.bisect_left(nums, 20), bisect.bisect_right(nums, 20))
print(bisect.bisect_left(nums, 25), bisect.bisect_right(nums, 25))
print(bisect.bisect_left(nums, 5), bisect.bisect_right(nums, 99))
```

20 is present three times, at positions 1, 2 and 3. `bisect_left` returns the position of the first 20, which
is 1, and `bisect_right` returns the position just after the last 20, which is 4. 25 is absent, so both return
the position where it would be inserted: 4, in front of 30. 5 is smaller than every value, so position 0. 99 is
larger than every value, so `len(nums)`, which is 5, a position that does not exist in the list yet.
:::

::: note Coming from Java or C++
`key=` replaces the comparator: you give a function of one item, not a function that compares two. (If you
really need a comparator, `functools.cmp_to_key` wraps one.) `bisect_left` is `std::lower_bound` and
`bisect_right` is `std::upper_bound`, returning an index where C++ returns an iterator. Java's
`Arrays.binarySearch` is a different thing: it returns the index of some matching item, or a negative number
when there is none. And `(lo + hi) // 2` cannot overflow in Python, because its integers grow as large as they
need to.
:::

## Your turn

::: arrange
A shop sells one of each item, and you have a fixed budget. Build the function that returns the largest number
of items you can buy. It sorts first, then makes one pass, buying from the cheapest upwards.

```python
def most_items(prices, budget):
    count = 0
    for p in sorted(prices):
        if p > budget:
            break
        budget -= p
        count += 1
    return count

print(most_items([7, 2, 9, 3, 4], 10))
```
:::

::: exercise lpy11 complete
A binary search on a list that is sorted downwards. The loop is written for you. Fill in the two missing parts:
the starting range, and the test that throws away a half.
:::

::: exercise lpy12 write
Now on your own: sort once, then find each value's place in the sorted order without scanning for it.
:::

::: explain
A list of n numbers is not sorted. In case (a) you need to know, once, whether one value is in it. In case (b)
you need to look up m different values, one after another. For each case, is it worth sorting the list first so
that you can use binary search? Give the costs.
---
In case (a), no: sorting costs O(n log n), and a plain scan costs only O(n). In case (b), yes, once m is more
than a handful: sort once for O(n log n), then every binary search costs O(log n), so the total is
O((n + m) log n) against O(n × m) for m scans. Sorting is a price paid once, and it pays off when the sorted
order is used many times.
:::

## How to recognise it

Think "sort first" when a question is about pairs or groups of items, the order of the input does not matter,
and n is too large for comparing all pairs. The signals are "closest", "smallest difference", "overlap"
and "rank". Say the cost as you propose it: "sorting is O(n log n), then one pass".

Think "binary search" when the statement says the input is sorted, or when you have sorted it yourself and will
look things up many times. The signals are "sorted", "first position where" and "how many are smaller than".

Sorting first does not pay for a single lookup in unsorted data: a scan is O(n), and the sort alone costs more.
Take care when the answer depends on the original positions, because sorting loses them: sort a copy, or keep
each position next to its value in a tuple. And binary search on data that is not sorted gives a wrong answer
without any error.

Next, use both under the clock in the gym: py08 sorts records by several keys, and py06 answers questions about
sorted lists with `bisect`.
