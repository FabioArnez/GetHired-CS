+++
id = "bs2"
title = "Not plainly sorted: which half can go?"
minutes = 40
tier = "core"
requires = ["bs1"]
leads_to = ["alg27", "alg28"]
summary = "Halve data that is not plainly sorted, by finding a question at the middle that proves which half holds the answer."
+++

**After this lesson you can** halve a search space that is not plainly sorted, by asking at `mid` a question
whose answer proves which half must contain what you are looking for, and say which property of the data makes
such a question exist.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A list of 1 000 000 heights rises strictly up to a single highest value and falls strictly after it. You have
read two neighbouring values and nothing else: `heights[400_000]` is 812 and `heights[400_001]` is 815. Where is
the highest value?

- [ ] Somewhere to the left of position 400 000 :: If the top were to the left, the list would already be falling here. 812 followed by 815 is a rise.
- [x] At position 400 001 or somewhere to its right :: Yes. The list is still rising at position 400 000, and it rises only before the top. One comparison has ruled out positions 0 to 400 000.
- [ ] At position 400 001 exactly :: 815 is larger than 812, but the list may go on rising after it. The comparison tells you the side, not the place.
- [ ] It cannot be known: the list is not sorted, so every value must be read :: The list is not sorted, but it is not arbitrary either. "Rises, then falls" is enough to tell from two neighbours on which side of the top you are standing.
:::

## The slow way, and why sorted-list thinking does not help

Call a list that rises strictly to one highest value and then falls strictly a **mountain**, and the position
of the highest value its **peak**. The obvious way to find the peak reads everything: `nums.index(max(nums))`
is O(n). That is fine for a short list in memory. It is too slow when n is huge, when every read is slow (a
measurement, a request to a server) or when the question is asked again and again.

The binary search of the sorting lesson seems to be of no use here: the list is not sorted, and there is no
target value to compare with. But the boundary lesson showed what binary search needs. It is not sorted values.
It is **a yes-or-no question whose answers switch once**. A mountain has one: "is the list falling at this
position?"

```text
position                 0    1    2    3    4    5    6
nums                     1    4    8    9    7    5    2

nums[i] > nums[i + 1]    no   no   no   yes  yes  yes  -
```

The answers run no, no, no, yes, yes, yes, and the first yes is the peak. The last position has no right
neighbour, so it has no answer. It is the peak when no position before it says yes, which is the case of a list
that rises all the way.

| n values | the scan reads | halving reads |
|---|---|---|
| 1 000 | 1 000 | at most 20 |
| 1 000 000 | 1 000 000 | at most 40 |

Halving reads two values per round, `nums[mid]` and its right neighbour.

## The recipe: four steps before you write the loop

The same four steps work on every shape of data in this lesson.

1. **Name what you are looking for.** One position, and the range of positions it can be in.
2. **Find the question at `mid`.** A question you can answer by looking at `mid` and perhaps a neighbour or an
   end of the range, whose answer **proves** that one half cannot contain what you are looking for.
3. **Keep the other half.** For each answer, decide whether `mid` itself stays (`hi = mid`) or goes
   (`lo = mid + 1`).
4. **Check that the range shrinks**, whichever answer comes, and that every index you read exists.

For the peak of a mountain:

```python
def peak_position(nums):
    lo, hi = 0, len(nums) - 1           # 1. the peak is one of the positions lo to hi
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[mid + 1]:   # 2. the question at mid: is the list falling here?
            hi = mid                    # 3. yes: the peak is mid or to its left
        else:
            lo = mid + 1                # 3. no, still rising: the peak is to the right of mid
    return lo                           # 4. mid < hi in every round, so mid + 1 exists
```

This is the first-true loop of the boundary lesson with the test "falling here". One thing changed: `hi` starts
at `len(nums) - 1`, not at `len(nums)`. In the boundary lesson the largest number of the range stood for "no
position passes". Here the positions that have an answer are 0 to `len(nums) - 2`, so "no position passes" is
`len(nums) - 1`: the last position, which is the right answer when the list only rises. The same choice keeps
the read of `nums[mid + 1]` safe, because `mid` is always smaller than `hi`.

Here is the loop on `[1, 4, 8, 9, 7, 5, 2]`, one row per round:

| round | `lo` | `hi` | `mid` | `nums[mid]` and `nums[mid + 1]` | falling? | move |
|---|---|---|---|---|---|---|
| 1 | 0 | 6 | 3 | 9 and 7 | yes | `hi = 3` |
| 2 | 0 | 3 | 1 | 4 and 8 | no | `lo = 2` |
| 3 | 2 | 3 | 2 | 8 and 9 | no | `lo = 3` |
| end | 3 | 3 | | | | return 3 |

Round 1 happened to look at the peak itself, and the search went on: a single look cannot know that it is the
peak. It only knows which side to keep.

Now step through the loop on another mountain. The shaded cells are the positions that can still be the peak,
from `lo` to `hi`, both included. The view stops three times and asks where `lo` or `hi` will be after the next
line.

::: trace span=nums[lo..hi]
Each round compares `nums[mid]` with its right neighbour. Watch which side of `mid` stays shaded.

```python
nums = [2, 3, 6, 10, 12, 11, 7, 4]
lo, hi = 0, len(nums) - 1
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] > nums[mid + 1]:
        hi = mid  #? hi
    else:
        lo = mid + 1  #? lo
print(lo, nums[lo])
```

Three rounds, six values read, and the values 2, 3, 6 and 4 were never looked at. Every cell that lost its
shade was ruled out by a comparison of two neighbours somewhere else.
:::

::: predict
`peak_position` is written for lists that rise strictly to one highest value and then fall strictly. A list
that only rises or only falls counts as such a list too. What does this print?

```python
def peak_position(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[mid + 1]:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(peak_position([3, 5, 9, 6, 2, 1]), peak_position([1, 2, 5, 9]), peak_position([9, 5, 2]))
```

In `[3, 5, 9, 6, 2, 1]` the first look is at position 2: 9 followed by 6 is a fall, so `hi = 2`. The next look,
at position 1, sees a rise, so `lo = 2`. In `[1, 2, 5, 9]` every look sees a rise, `lo` climbs to `hi`, and the
answer is the last position, 3. That is why `hi` starts at `len(nums) - 1`. In `[9, 5, 2]` every look sees a
fall, and `hi` comes down to 0.
:::

::: quiz
This loop was written for lists that rise strictly to one highest value and then fall strictly. Someone calls it
on `[1, 9, 2, 3, 6, 4]`, which has two tops, 9 and 6. What happens?

```python
def peak_position(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[mid + 1]:
            hi = mid
        else:
            lo = mid + 1
    return lo
```

- [ ] It returns 1, the position of the largest value in the list :: The loop never looks at the 9. Trace round 1: `mid` is 2, and 2 followed by 3 is a rise, so positions 0 to 2 are thrown away, the 9 with them.
- [x] It returns 4, a top that is not the highest one :: Right. A rise at `mid` proves that some top lies to the right, and the loop finds one. It does not prove that the highest top is there. "One top only" was the property that turned the question at `mid` into a proof.
- [ ] It raises `IndexError` :: `mid` is always smaller than `hi`, so `mid + 1` is at most `hi`, a valid index whatever the values are.
- [ ] It never ends :: Each branch shrinks the range whatever the values are. Whether the loop ends does not depend on the data. Whether its answer is right does.
:::

## What it costs

Each round reads two values and halves the range: **O(log n) time, O(1) extra space**. A mountain of a million
values needs at most 20 rounds.

Run this to compare. `top` is the position of the peak. Change it to `5` and to `n - 1` and run again: the
number of values read by the halving hardly moves.

```python run
import time

def peak_position(nums):
    lo, hi = 0, len(nums) - 1
    reads = 0
    while lo < hi:
        mid = (lo + hi) // 2
        reads += 2
        if nums[mid] > nums[mid + 1]:
            hi = mid
        else:
            lo = mid + 1
    return lo, reads

n = 2_000_000
top = 1_234_567
# a mountain: the values rise up to position `top`, then fall
nums = list(range(top)) + list(range(top, top - (n - top), -1))

start = time.perf_counter()
by_scan = nums.index(max(nums))
scan_ms = (time.perf_counter() - start) * 1000
start = time.perf_counter()
by_halving, reads = peak_position(nums)
halving_ms = (time.perf_counter() - start) * 1000
print(f"scan:    position {by_scan}, {n} values read, {scan_ms:.3f} ms")
print(f"halving: position {by_halving}, {reads} values read, {halving_ms:.3f} ms")
```

## A harder question at `mid`: pairs with one single

A second shape. *In `nums` every value appears exactly twice, and the two copies stand next to each other.
One value is the exception: it appears only once. Find its position.*

```text
position     0    1    2    3    4    5    6    7    8
nums         3    3    5    5    8    9    9    12   12
```

A scan that compares neighbours is O(n). To halve, go through the recipe.

**1. Name what you are looking for.** The position of the single value. It is one of the positions 0 to
`len(nums) - 1`.

**2. Find the question at `mid`.** Look at where the pairs start. To the left of the single value every pair
starts at an even position: 0 and 2 above. The single value takes one position only, so to its right everything
is shifted by one, and every pair starts at an odd position: 5 and 7. So stand on an even position and ask:
**does this value match its right neighbour?**

| even position `i` | `nums[i]` and `nums[i + 1]` | do they match? |
|---|---|---|
| 0 | 3 and 3 | yes |
| 2 | 5 and 5 | yes |
| 4 | 8 and 9 | no |
| 6 | 9 and 12 | no |

The answers run yes, yes, no, no: one switch. The first even position that says no is the single value.
Position 8 has no right neighbour, and it is the answer when no position before it says no.

**3. Keep the other half.** A match at `mid` proves that the single value is to the right of this pair:
`lo = mid + 2`. No match proves that it is at `mid` or to its left: `hi = mid`.

**4. Check that the range shrinks.** `lo` and `hi` stay even all the time. Inside the loop `mid` is even and
smaller than `hi`, so `mid + 1` exists, and both moves make the range smaller.

```python
def single_position(nums):
    lo, hi = 0, len(nums) - 1               # 1. even positions from lo to hi
    while lo < hi:
        mid = (lo + hi) // 2
        if mid % 2 == 1:
            mid -= 1                        #    stand on an even position
        if nums[mid] == nums[mid + 1]:      # 2. does the value match its right neighbour?
            lo = mid + 2                    # 3. yes: the single value is to the right of this pair
        else:
            hi = mid                        # 3. no: it is at mid or to its left
    return lo                               # 4. lo and hi are even and have met
```

On the list above: round 1 has `lo = 0`, `hi = 8`, `mid = 4`. The values 8 and 9 do not match, so `hi = 4`.
Round 2 has `mid = 2`. The values 5 and 5 match, so `lo = 4`. The loop ends and returns 4, the position of the
8.

Run this to see the answers of the question at every even position. Then move the single value: delete the `8`
and write a `10` in front of the first `12`. The answers still run match, ..., match, do not match.

```python run
nums = [3, 3, 5, 5, 8, 9, 9, 12, 12]
for i in range(0, len(nums) - 1, 2):
    verdict = "match" if nums[i] == nums[i + 1] else "do not match"
    print(f"even position {i}: {nums[i]} and {nums[i + 1]} {verdict}")
```

Notice what the question never used: the order of the values. The list above happens to be sorted, but
`[8, 8, 3, 6, 6, 1, 1]` works as well. The property that makes the question exist is "the copies of a value are
neighbours, and exactly one value has no copy". Binary search needs a property of that kind, and "sorted" is
only the most common one.

::: trace span=nums[lo..hi]
The single value is one of the shaded cells. Watch `mid` step back to an even position in the last round.

```python
nums = [1, 1, 4, 6, 6, 8, 8, 9, 9]
lo, hi = 0, len(nums) - 1
while lo < hi:
    mid = (lo + hi) // 2
    if mid % 2 == 1:
        mid -= 1
    if nums[mid] == nums[mid + 1]:
        lo = mid + 2  #? lo
    else:
        hi = mid  #? hi
print(lo, nums[lo])
```

Three rounds for nine values. `lo` and `hi` stayed on even positions throughout, and they met at position 2, on
the 4.
:::

::: predict
In each list every value appears twice, side by side, except one value that appears once. `single_position`
returns the position of that value. What does this print?

```python
def single_position(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid % 2 == 1:
            mid -= 1
        if nums[mid] == nums[mid + 1]:
            lo = mid + 2
        else:
            hi = mid
    return lo

print(single_position([4, 4, 6, 6, 7, 7, 9]))
print(single_position([1, 2, 2, 5, 5]))
print(single_position([8, 8, 3, 6, 6, 1, 1]))
```

In the first list every even position that has a right neighbour finds a match, so `lo` moves right until it
meets `hi` at position 6, the 9. In the second list no even position finds a match, and `hi` comes down to 0.
The third list is not sorted at all, and the search is still right: the 3 at position 2 is the first even
position whose right neighbour is a different value.
:::

## Rotated sorted lists: one observation

One more shape, because two gym exercises are built on it. Take a sorted list of different values, cut it in
two parts and swap the parts. The result is called a **rotated** sorted list:

```text
sorted                 1    3    5    7    9    11   13
cut after the 5        1    3    5  | 7    9    11   13
swap the two parts     7    9    11   13   1    3    5
```

It rises, drops once, and rises again, and every value after the drop is smaller than every value before it. It
is not a mountain: almost everywhere `nums[mid]` is followed by a larger value, to the left of the drop and to
the right of it, so a look at the neighbour does not tell you on which side the drop is.

The question that works compares `nums[mid]` with an end of the range. The list has one drop only. So the drop
is in the left half or in the right half, and **the half without the drop is sorted in the ordinary way**. (A
list that was cut at its very start has no drop at all, and then both halves are sorted.) One comparison tells
you which half is sorted:

```text
position     0    1    2    3    4    5    6
                            mid

nums         7    9    11   13   1    3    5      nums[0] = 7 is at most nums[3] = 13:
             <---- sorted --->                    no drop between them, 0 to 3 is sorted

nums         11   13   1    3    5    7    9      nums[0] = 11 is greater than nums[3] = 3:
                            <--- sorted --->      the drop is on the left, so 3 to 6 is sorted
```

A stretch that starts with a larger value than it ends with must contain the drop. A stretch that starts with a
smaller value than it ends with cannot contain it, because after the drop every value is smaller than every
value before it. This lesson stops at the observation. What to do with a half that you know to be sorted is the
work of alg27 and alg28.

::: quiz
A sorted list of different numbers was cut in two parts, and the parts were swapped. You can see three of its
values and nothing else: the first value is 40, the value in the middle is 12, and the last value is 31. Which
statement is certain?

- [ ] The stretch from the first value to the middle is sorted :: A sorted stretch cannot start at 40 and end at 12. The drop of the list lies somewhere in this half.
- [x] The stretch from the middle to the last value is sorted :: Right. From 40 down to 12 there must be a drop, and the list has only one. So no drop is left for the other half.
- [ ] Both halves are sorted :: That would need a list without a drop between its first value and its middle, and 40 followed later by 12 shows one.
- [ ] Nothing is certain until the values in between are read :: The list has exactly one drop. The two values at the ends of a half are enough to tell whether the drop is inside it.
:::

::: note Coming from Java or C++
Code that looks at a neighbour of `mid` must make sure the neighbour exists. In Java an index of -1 throws an
exception, and in C++ it is undefined behaviour. In Python `nums[-1]` is legal: it is the last item. So a
`nums[mid - 1]` with `mid` equal to 0 does not crash. It quietly compares with the far end of the list and the
search goes the wrong way. `nums[mid + 1]` beyond the end does raise `IndexError`. The loops of this lesson look
to the right only, and `mid < hi` keeps that read inside the range.
:::

::: note When the right end is not known
Sometimes sorted data has no known length: a feed you can only read as `read(i)`, or a file too large to
measure. Find a right end first, by doubling: try the positions 1, 2, 4, 8, and so on, until the test passes or
the data runs out. The boundary then lies between the last two positions tried, and the usual loop finds it
there. If the boundary is at position p, both parts take about log₂ p reads, however long the data is.
:::

## Your turn

::: arrange
A valley is the opposite of a mountain: the list falls strictly to one lowest value and then rises strictly.
Build the function that returns the position of the lowest value.

```python
def lowest_position(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(lowest_position([9, 6, 4, 1, 3, 8]))
```
:::

::: exercise lbs03 complete
Two lists that agree up to one point, and nothing in them is sorted. The loop is written for you. Fill in the
starting range and the question at `mid`.
:::

::: exercise lbs04 write
Now on your own, and this time the thing you look for is not in the list at all. Go through the recipe: name
what you are looking for, then find a question about one position whose answers switch once.
:::

::: explain
Binary search is usually introduced as a way to search a sorted list. What does a list really need for a
binary search to work on it? Give one example of a list that is not sorted and still has it, and say what goes
wrong when a list does not have it.
---
It needs a question that can be answered by looking at one position, perhaps with a neighbour or an end of the
range, and whose answer proves that one half cannot contain what you are looking for. A list that rises to one
top and then falls has such a question ("is it falling here?" tells on which side the top is), and so has a
list of neighbouring pairs with one single value ("does this even position match its neighbour?"). Without such
a property the loop still halves and still ends, but it throws a half away without proof: the answer is wrong,
and no error says so.
:::

## How to recognise it

Think of halving whenever a problem statement describes the **shape** of the data: "rises and then falls",
"sorted and then rotated", "every value twice except one", "the two lists are equal up to one change". Other
signals are a request for O(log n) on data that is not sorted, and reads that are slow or expensive. Before you
write the loop, say the proof aloud: "if I see this at `mid`, the answer cannot be in that half, because ...".

It does not apply to arbitrary data. If no look at `mid` can rule out a half, every value has to be read: the
largest value of an unordered list costs O(n), and no trick with `mid` changes that.

Next, use the rotated-list observation under the clock in the gym: alg27 searches a rotated sorted list for a
value, and alg28 finds its smallest value.
