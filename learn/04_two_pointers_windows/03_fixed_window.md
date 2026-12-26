+++
id = "win1"
title = "A window of fixed size: update, do not recompute"
minutes = 35
tier = "core"
requires = ["cost1", "pyds1"]
leads_to = ["py12", "alg14"]
summary = "Answer a question about every k items in a row in O(n): add the item that enters, take off the item that leaves."
+++

**After this lesson you can** answer a question about every stretch of k consecutive items in O(n) by sliding
a window: add the item that enters, remove the item that leaves, and never recompute the stretch.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this program and work out the list it prints.

```python
nums = [4, 2, 7, 1, 8]
k = 3
total = sum(nums[:k])
sums = [total]
for i in range(k, len(nums)):
    total += nums[i] - nums[i - k]
    sums.append(total)
print(sums)
```

`total` starts as the sum of the first three values, 4 + 2 + 7 = 13. Each round adds one value and subtracts
the value three places before it: 13 + 1 - 4 = 10, then 10 + 8 - 2 = 16. Those are the sums of 2, 7, 1 and of
7, 1, 8. The program has the sum of every three neighbours, and after the first sum it never added three
values up again.
:::

## The slow way: add every stretch up again

A **stretch** of a list is a run of neighbouring values, what a slice `nums[i:j]` gives you. Interviewers call
it a contiguous subarray. A **window** is a stretch that you move along the list, and in this lesson its
length is fixed: always k values.

Here is the problem. *A shop has its sales for each of n days. What is the largest total of any k days in a
row?*

The direct way takes every possible start and adds up the k values from there: `sum(nums[start:start + k])`.
The first start is 0 and the last is n - k, so there are **n - k + 1** stretches, and each costs k additions:

| n values | k | stretches (n - k + 1) | additions |
|---|---|---|---|
| 1 000 | 10 | 991 | 9 910 |
| 100 000 | 1 000 | 99 001 | 99 001 000 |
| 100 000 | 50 000 | 50 001 | 2 500 050 000 |

That is O(n × k), and with k near half of n it is about n²/4. Most of the work is repeated. Two neighbouring
stretches share k - 1 of their k values:

```text
position       0    1    2    3    4    5
nums           4    2    7    1    8    3

start 0       [4    2    7]                   sum 13
start 1            [2    7    1]              sum 10  =  13 - 4 + 1
start 2                 [7    1    8]         sum 16  =  10 - 2 + 8
start 3                      [1    8    3]    sum 12  =  16 - 7 + 3
```

Each sum is the one before it, minus the value that dropped out on the left, plus the value that came in on
the right. Two steps, whatever k is.

## The idea: slide the window

Keep the sum of the current window in one variable and correct it as the window moves. Every solution of this
kind has the same three steps.

1. **Build the first window.** Add up the first k values. This is the only time k values are added.
2. **Slide.** Move the window one place to the right: **add the entering item** and **take off the leaving
   item**.
3. **Record.** The total now belongs to the new window. Use it: compare it with the best so far, append it to
   a list, count it.

```python
def best_window_sum(nums, k):
    total = sum(nums[:k])             # 1. build the first window
    best = total                      # 3. record
    for i in range(k, len(nums)):     # 2. slide: position i enters
        total += nums[i]              #    add the entering item
        total -= nums[i - k]          #    take off the leaving item
        best = max(best, total)       # 3. record
    return best
```

Here it is on `[4, 2, 7, 1, 8, 3]` with `k = 3`, one row per window:

| `i` | enters: `nums[i]` | leaves: `nums[i - k]` | the window is now | `total` | `best` |
|---|---|---|---|---|---|
| (first window) | | | positions 0 to 2 | 13 | 13 |
| 3 | 1 | 4 | positions 1 to 3 | 10 | 13 |
| 4 | 8 | 2 | positions 2 to 4 | 16 | 16 |
| 5 | 3 | 7 | positions 3 to 5 | 12 | 16 |

### Which item leaves

When position `i` enters, the window must end at `i` and hold k positions. Count k positions back from `i`:
they are `i - k + 1`, ..., `i - 1`, `i`. The position before the first of them, `i - k`, is the one that has
left. Check it on the table: with `k = 3` and `i = 4` the window is positions 2, 3, 4, and position 1 = 4 - 3
has left.

Now step through the slide on another list. In this version the two ends of the window have names of their
own, `left` and `right`, so that the view can shade the window. The first loop builds the first window one
item at a time. In the second loop `right` is the `i` of the code above, and when the update runs, `left` is
`i - k`, the position that leaves. Three times the view stops and asks you for the new total.

::: trace span=nums[left..right]
The shaded part grows while the first window is built. After that, each new `right` makes it one cell too
wide for a moment: the old window plus the entering item. The update settles the total, and `left += 1` lets
the leaving item go.

```python
nums = [3, 5, 1, 6, 2, 7]
k = 3
left = 0
total = 0
for right in range(k):
    total += nums[right]
best = total
for right in range(k, len(nums)):
    total += nums[right] - nums[left]  #? total
    left += 1
    best = max(best, total)
print(best)
```

Only the first total needed three additions. Every later total came from the one before it with one addition
and one subtraction, and no value was read more than twice: once when it entered and once when it left.
:::

::: quiz
A window of `k` values slides along `nums`. Its total has now taken in the entering value `nums[i]`, so for
a moment it covers k + 1 values. Which value must be subtracted so that it is the total of the k values that
end at position `i`?

- [ ] `nums[i - k + 1]` :: That is the first value of the new window. Count the k positions that end at `i`: they run from `i - k + 1` to `i`, and all of them stay.
- [ ] `nums[i - 1]` :: That value entered one round ago and is still inside. A window loses its oldest value, at the other end.
- [x] `nums[i - k]` :: Yes. The new window covers positions `i - k + 1` to `i`, and the position before the first of them is the one that has left.
- [ ] `nums[0]` :: Only the first slide removes position 0. After that, the position that leaves moves along with the window.
:::

### Two traps at the edges

**How many windows are there?** A list of n values has n - k + 1 windows of k values, not n and not n - k.
Step 1 builds the first of them, and the loop `range(k, len(nums))` runs n - k times, once for each of the
others. With n = 6 and k = 3 that is 1 + 3 = 4 windows, the four rows of the table.

**What if k is larger than the list?** Then there is no window at all. Python will not tell you. A slice never
raises: when `k` is too large, `nums[:k]` returns the whole list, `sum` adds up fewer than k values, the loop
does not run, and a number comes back that is not the sum of any window. Decide what the answer should be in
that case (`None`, 0, an error) and test `k > len(nums)` before you build the first window.

::: predict
This function should return the largest sum of `k` values in a row. It has no check for a `k` that is larger
than the list. Work out the two numbers it prints.

```python
def best_window_sum(nums, k):
    total = sum(nums[:k])
    best = total
    for i in range(k, len(nums)):
        total += nums[i] - nums[i - k]
        best = max(best, total)
    return best

print(best_window_sum([4, 2, 7, 1, 8], 2), best_window_sum([4, 2, 7], 5))
```

The first call is the normal case: a list of five values has 5 - 2 + 1 = 4 pairs of neighbours, with the sums
6, 9, 8 and 9. In the second call no five values in a row exist. But `nums[:5]` on a list of three values
returns all three, so `total` starts at 13, the loop `range(5, 3)` is empty, and 13 comes back as if it were
an answer.
:::

## What it costs

Run both versions. Then change `k = 2000` to `k = 200` and run again: the slow one becomes several times
faster, and the fast one hardly changes, because its work does not depend on k.

```python run
import time

def best_sum_slow(nums, k):
    best = sum(nums[:k])
    for start in range(1, len(nums) - k + 1):
        best = max(best, sum(nums[start:start + k]))    # k additions, every time
    return best

def best_sum_fast(nums, k):
    total = sum(nums[:k])
    best = total
    for i in range(k, len(nums)):
        total += nums[i] - nums[i - k]                  # two steps, every time
        best = max(best, total)
    return best

nums = [(7 * i) % 101 for i in range(20000)]
k = 2000
for f in (best_sum_slow, best_sum_fast):
    start = time.perf_counter()
    answer = f(nums, k)
    print(f"{f.__name__}: answer {answer}, {(time.perf_counter() - start) * 1000:.1f} ms")
```

- **Time:** k additions for the first window, then one addition and one subtraction for each of the n - k
  slides. That is fewer than 2n steps whatever k is: **O(n)**.
- **Space:** one number. **O(1)** extra memory.

In an interview: "adding every window up again is O(n × k). Neighbouring windows differ by one item at each
end, so I update the sum in O(1) per step: O(n) time, O(1) extra space."

There is another way to get the sum of a stretch: a table of running totals (prefix sums), in which entry j
holds the sum of the first j values, so that `prefix[i + k] - prefix[i]` is the sum of `nums[i:i + k]`. The
table costs O(n) extra memory, and it is the better choice when stretches of different lengths are asked about
in any order. When every stretch has the same length and they follow one another, the window needs no table,
and its idea also works for summaries that are not sums, as the next section shows.

::: quiz
A colleague's version passes every test. What is its time complexity for a list of n values and a window of k
values?

```python
def best_window_sum(nums, k):
    best = sum(nums[:k])
    for i in range(k, len(nums)):
        best = max(best, sum(nums[i - k + 1:i + 1]))
    return best
```

- [ ] O(n), because there is one loop :: Count the work inside the loop, not the loops you can see. What does `sum(nums[i - k + 1:i + 1])` have to touch in each round?
- [ ] O(k), because only k values are in the window at any time :: That is the size of one window. The loop still runs n - k times, so n has to appear in the cost.
- [x] O(n × k), because every round adds k values up again :: Right. The slice copies k values and `sum` adds them, in each of n - k rounds. The loop looks like a slide, but nothing is carried from one window to the next.
- [ ] O(n²), whatever k is :: With k = 2 each round touches two values and the whole run is about 2n steps. The cost depends on both numbers.
:::

## When the window holds more than a sum

A new problem. *For every stretch of k values in a row, how many different values does it contain?*

A sum cannot answer that. What you keep about the items in the window, the **window state**, is now a dict
that maps each value in the window to the number of copies of it in the window. The number of different
values is then the number of keys, `len(counts)`.

The three steps are the same. What changes is what it means to add an item and to take one off:

- **Add the entering item:** its count goes up by one. `counts.get(x, 0)` gives 0 for a value that is not in
  the dict yet, where `counts[x]` would raise `KeyError`.
- **Take off the leaving item:** its count goes down by one, and **a count that reaches zero is deleted**. A
  key with the count 0 would still be a key, and `len(counts)` would count a value that is no longer in the
  window.

```python
def distinct_in_windows(nums, k):
    if k > len(nums):
        return []                                         # no window at all
    counts = {}
    for x in nums[:k]:                                    # 1. build the first window
        counts[x] = counts.get(x, 0) + 1
    result = [len(counts)]                                # 3. record
    for i in range(k, len(nums)):                         # 2. slide
        entering = nums[i]
        counts[entering] = counts.get(entering, 0) + 1    #    add the entering item
        leaving = nums[i - k]
        counts[leaving] -= 1                              #    take off the leaving item
        if counts[leaving] == 0:
            del counts[leaving]                           #    a count of zero must go
        result.append(len(counts))                        # 3. record
    return result
```

Here it is on `[5, 2, 5, 5, 3, 2]` with `k = 3`:

| `i` | enters | leaves | `counts` afterwards | `len(counts)` |
|---|---|---|---|---|
| (first window) | | | {5: 2, 2: 1} | 2 |
| 3 | 5 | 5 | {5: 2, 2: 1} | 2 |
| 4 | 3 | 2 | {5: 2, 3: 1} | 2 |
| 5 | 2 | 5 | {5: 1, 3: 1, 2: 1} | 3 |

In round 4 the only 2 leaves: its count drops to 0 and the key is deleted. In round 5 a 5 leaves while another
5 stays: its count drops to 1 and the key remains.

Each slide is a few dict operations, each O(1) on average, so the whole run is **O(n)** time. The dict never
holds more than k + 1 keys: **O(k)** extra memory.

Step through it. The view stops each time a value is about to leave and asks what its count will be. A count
of 0 means that the next step deletes the key.

::: trace span=nums[left..right]
`counts` describes the shaded cells. It is behind for a moment each time a value enters or leaves: watch it
catch up.

```python
nums = [7, 4, 7, 4, 9, 9]
k = 3
counts = {}
left = 0
for right in range(k):
    entering = nums[right]
    counts[entering] = counts.get(entering, 0) + 1
print(len(counts))
for right in range(k, len(nums)):
    entering = nums[right]
    counts[entering] = counts.get(entering, 0) + 1
    leaving = nums[left]
    counts[leaving] -= 1  #? counts[leaving]
    if counts[leaving] == 0:
        del counts[leaving]
    left += 1
    print(len(counts))
```

The dict was built once and then corrected twice per slide. The last 7 took its key with it when it left, and
that is why the final window counts two different values and not three.
:::

::: quiz
A window slides along `nums`. The dict `counts` maps each value in the window to its number of copies there,
and the answer for each window is `len(counts)`, the number of different values. A copy of the value
`leaving` drops out of the window. Which update keeps `len(counts)` right?

- [ ] `del counts[leaving]` :: The window may hold other copies of that value. Deleting the key forgets them all, and the next copy that leaves raises `KeyError`.
- [ ] `counts[leaving] -= 1` and nothing more :: When the last copy leaves, the key stays behind with the count 0, and `len(counts)` still counts it.
- [x] Subtract 1 from `counts[leaving]`, and delete the key if 0 is left :: Yes. The dict must describe exactly the items in the window: one copy fewer, and no entry at all once no copy is left.
- [ ] Throw `counts` away and count the k values now in the window from scratch :: That gives the right dict and costs k steps on every slide: the recomputing that the window was meant to remove.
:::

## The simplest window: everything so far

Some questions compare each item with **everything before it**, not with the last k items. Then the window
starts at position 0 and never loses an item. Its left end stays where it is and only the right end moves, so
step 2 keeps its first half and drops its second: items enter, and nothing leaves.

An example. *How many values of a list are records, that is, larger than every value before them?* The slow
way looks back over all the earlier values for each value: O(n²). But one number says all you need to know
about the past, the largest value so far:

```python
def count_records(nums):
    records = 0
    highest = None                            # the summary of everything to the left
    for x in nums:
        if highest is None or x > highest:    # ask the summary about the current item
            records += 1
            highest = x                       # then take the current item into the summary
    return records
```

On `[3, 5, 2, 5, 8]` the records are 3, 5 and 8. The second 5 is not larger than the 5 before it.

The order inside the loop is "ask the summary, then update it", so that the summary describes the items
before the current one and not the current one itself.

Because nothing leaves, the summary never has to give an item back. That is what allows a largest-so-far or a
smallest-so-far here. In a window of fixed size they would not do: when the largest value leaves, the summary
cannot tell you which value is the largest now. Sums and counts can give an item back, by subtracting it.

::: predict
`total` is the sum of all the values before the current one. Work out what this prints.

```python
def count_big(nums):
    total = 0
    big = 0
    for x in nums:
        if x > total:
            big += 1
        total += x
    return big

print(count_big([2, 1, 4, 9, 3, 20]))
```

The function counts the values that are larger than everything before them put together. The totals before
each value are 0, 2, 3, 7, 16 and 19, so 2, 4, 9 and 20 count, and 1 and 3 do not. The test comes before
`total += x`: had the value been added first, it would be compared with a total that includes itself.
:::

::: note Coming from Java or C++
The technique is the same in every language. The traps are Python's. A slice past the end of a list returns
what is there and raises nothing, so `nums[:k]` with `k` too large is a shorter list. A Java loop over the
first k elements of a shorter array stops with an exception, and in C++ it is undefined behaviour. A negative
index counts from the end, so `nums[i - k]` with `i < k` reads a value from the far end of the list and no
error tells you. `sum(nums[i:i + k])` is one expression and k
steps, plus a copy of k values. And Python integers never overflow, so a running total needs no `long`.
:::

## Your turn

::: arrange
Build a function that counts the stretches of `k` values in a row whose sum is at least `limit`. All three
steps are here: build the first window, slide, record.

```python
def busy_stretches(nums, k, limit):
    total = sum(nums[:k])
    busy = 1 if total >= limit else 0
    for i in range(k, len(nums)):
        total += nums[i] - nums[i - k]
        if total >= limit:
            busy += 1
    return busy

print(busy_stretches([4, 2, 7, 1, 8, 3], 3, 13))
```
:::

::: exercise lwin01 complete
The first window and the loop are written for you. Fill in the slide and the record step. The answer is not a
sum this time, so think about what the record step has to remember.
:::

::: exercise lwin02 write
Now the whole window on your own. Its state has two parts. Decide first what each part is for, and what
happens to each when a value enters and when a value leaves.
:::

::: explain
A list has n values, and you need the sum of every stretch of k values in a row. Why does a sliding window
need fewer than 2n steps where adding each stretch up needs about n × k? And what must be true of the summary
you keep for "take off the leaving item" to be possible?
---
Two neighbouring stretches share k - 1 of their k values: the later one has one more value on the right and
one fewer on the left. So its sum is the earlier sum plus the entering value minus the leaving value, two
steps for each window, where adding it up again costs k steps. That works when the summary can be corrected
for one leaving item without looking at the others: a sum by subtracting, a dict of counts by lowering one
count. The largest value of the window cannot be corrected like that, because once the largest leaves, the
summary does not say which value is the largest now.
:::

## How to recognise it

Reach for a window of fixed size when a problem asks about **every k items in a row**: "any k consecutive
days", "each window of size k", "the last k readings". The slow solution has an inner loop, or a `sum` of a
slice, that goes over almost the same k items again and again, shifted by one place.

Then check that the summary can be updated: one item enters, one leaves, and you can account for both in
O(1). A sum, a count of the items of one kind and a dict of counts can. The largest or the smallest value of
each window cannot, and needs a structure from a later module. And when the stretch has no fixed length ("the
longest stretch such that ..."), there is nothing to slide: the window has to grow and shrink, which is the
next lesson.

Next, in the gym: in py12 the values arrive one at a time, so there is no `nums[i - k]` to read, and you have
to decide what to store to know which value leaves. alg14 is a sweep that carries a summary of everything to
its left, and the work is to find which one number about the past is enough.
