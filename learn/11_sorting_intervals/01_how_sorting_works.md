+++
id = "sort1"
title = "How sorting works: merge sort and quicksort"
minutes = 50
tier = "deep"
requires = ["pyds6", "rec2"]
leads_to = ["py08", "alg47"]
summary = "Explain merge sort and quicksort step by step, where O(n log n) comes from, and what stable and in place mean."
+++

**After this lesson you can** merge two sorted lists with two positions, explain merge sort and quicksort in
three steps each, say where O(n log n) comes from and what makes quicksort fall to O(n²), and say what "stable"
and "in place" mean for a sort.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Both lists are sorted. Each round of the loop compares one value of `left` with one value of `right` and moves
the smaller one to `out`. Work out what the program prints: the finished list, and the number of comparisons.

```python
left = [2, 5, 9]
right = [3, 4, 10, 12]
out = []
i, j = 0, 0
compared = 0
while i < len(left) and j < len(right):
    compared += 1
    if left[i] <= right[j]:
        out.append(left[i])
        i += 1
    else:
        out.append(right[j])
        j += 1
out = out + left[i:] + right[j:]
print(out, compared)
```

Every comparison moves one value to `out` for good: 2, 3, 4, 5 and 9. After five comparisons `left` has run
out, and the 10 and the 12 are copied without being compared with anything. If you answered 12, you let every
value of one list meet every value of the other. The loop never looks back: a value that has been moved is
never compared again, so seven values cannot need more than six comparisons.
:::

## Opening the box

In the lesson on sorting and binary search, `sorted` was a closed box with a price on it: O(n log n). This
lesson opens the box. You will rarely write a sort yourself, but interviewers ask how one works, and the two
ideas inside it, the merge and the partition, solve other problems as well.

Start with the way most people sort a hand of cards: find the smallest card and put it first, find the
smallest of the rest and put it second, and so on. Finding the smallest of n values takes n - 1 comparisons,
the next round n - 2, then n - 3. Together that is n × (n - 1) / 2, the number of pairs from the lesson on
counting steps:

| n | the smallest first, again and again: about n²/2 comparisons | a sort that needs n × log₂ n steps |
|---|---|---|
| 1 000 | 500 000 | 10 000 |
| 1 000 000 | 500 000 000 000 | 20 000 000 |

The opening question shows the way out. Two lists that are **already sorted** can be made into one sorted list
with at most one comparison per value.

## The merge: two sorted lists, two positions

To **merge** two sorted lists is to combine them into one sorted list. Call the first value of a list that
has not been moved yet its **front**. The position `i` is the front of `left`, and `j` is the front of `right`.

1. **Compare the two fronts.**
2. **Move the smaller one to the output**, and move its position one step on. On a tie, take the front of
   `left`.
3. **When one list has run out, copy the rest of the other.**

Why is the smaller front the right value to move? Each list is sorted, so its front is the smallest value it
still has. The smaller of the two fronts is therefore the smallest of everything that is left.

The opening question ran these steps: five rounds of steps 1 and 2, which moved 2, 3, 4, 5 and 9, and then
step 3, which copied the 10 and the 12.

**What it costs.** Every comparison moves one value, so n values in all need at most n - 1 comparisons: O(n)
time. The output is a new list: O(n) extra memory.

Now do a merge yourself. This one has ties.

::: hand show=left,right,out mark=left[i] mark=right[j]
Merge the sorted lists `left` and `right` into `out`. The markers `i` and `j` show the front of each list: its
first value that has not been moved yet. Each time, click the cell with the smaller of the two fronts. It is
added to `out`, and its marker moves on. On a tie, click the front of `left`. When all the values of one list
have been moved, click the cells that are left in the other list, from left to right. Press Done when `out`
holds all seven values.

```python
left = [2, 5, 5, 9]
right = [1, 5, 7]
out = []
i, j = 0, 0
while i < len(left) or j < len(right):
    if j == len(right) or (i < len(left) and left[i] <= right[j]):
        out.append(left[i])  #! pick left[i]
        i += 1
    else:
        out.append(right[j])  #! pick right[j]
        j += 1
```

Six comparisons for seven values: the 9 needed none, because `right` had run out. Look at the three 5s in
`out`. The two from `left` come first, in the order they had in `left`, and the 5 from `right` comes after
them. The tie rule did that, and it will matter later in this lesson.
:::

## Merge sort: split, sort the halves, merge

A merge needs two sorted lists. Where do they come from? From the same trick on shorter lists. Cut the list
into two halves, sort each half, and merge the two results. Sorting a half is the same job on a shorter list,
so the function calls itself, and a list of one value, or of none, is sorted as it stands: that is the base
case. The lesson on recursion that branches gave this shape a name, **divide and conquer**: split the input,
solve the parts, join the answers.

1. **Split** the list in the middle.
2. **Sort the halves**: two calls of the same function.
3. **Merge** the two sorted halves.

```python
def merge(left, right):
    out = []
    i, j = 0, 0
    while i < len(left) and j < len(right):    # 1. compare the two fronts
        if left[i] <= right[j]:                # 2. move the smaller one; a tie goes to `left`
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])                       # 3. one list has run out:
    out.extend(right[j:])                      #    copy the rest of the other
    return out

def merge_sort(nums):
    if len(nums) <= 1:                         # base case: nothing to sort
        return nums
    mid = len(nums) // 2                       # 1. split
    left = merge_sort(nums[:mid])              # 2. sort the halves
    right = merge_sort(nums[mid:])
    return merge(left, right)                  # 3. merge
```

Like `sorted`, `merge_sort` returns the sorted values and leaves `nums` as it was. Notice where the work is
done. Splitting compares nothing. Every comparison of the whole sort happens inside a merge, on the way back
up from the calls.

Step through it on five values. This program sorts the letters of a word and not a list of numbers, because
the drawing of the calls can then write into every call what it was given. Letters are compared by their
place in the alphabet. The merge is one step here: `heapq.merge` is the library's own merge of sorted inputs,
and `"".join` glues the merged letters into one string.

::: trace calls=merge_sort
Watch the tree of calls: it splits on the way down and merges on the way up. Three times the view asks what a
merge will produce.

```python
import heapq

def merge_sort(word):
    if len(word) <= 1:
        return word
    mid = len(word) // 2
    left = merge_sort(word[:mid])
    right = merge_sort(word[mid:])
    merged = "".join(heapq.merge(left, right))  #? merged
    return merged

print(merge_sort("HALVE"))
```

Nine calls for five letters: 2n - 1, as in the lesson on recursion that branches. No merge started before
both of its halves had come back sorted, and the call for `LVE` did not start before the call for `HA` had
returned. Now read the tree one row at a time: no letter belongs to two calls of the same row, so the merges
of one row handle at most five letters between them.
:::

## What it costs: log n levels, n steps on each

Count the work level by level, as the lesson on recursion that branches counted calls. Take n = 8:

```text
level 1               [ 8 values ]                 1 merge  that produces 8 values
level 2         [ 4 values ]  [ 4 values ]         2 merges that produce 4 values each
level 3       [ 2 ]  [ 2 ]      [ 2 ]  [ 2 ]       4 merges that produce 2 values each
level 4       1  1   1  1       1  1   1  1        8 lists of one value: nothing to merge
```

A merge costs one step for each value it produces. So the merges of one level cost 8 steps between them, on
every level: the lists get shorter on the way down, and there are more of them. Halving 8 reaches 1 after 3
halvings, so 3 levels have merges, and the sort costs 8 × 3 = 24 steps. In general there are log₂ n levels
with merges and n steps on each.

- **Time: O(n log n)**, on every input. The shape of the tree depends only on the length of the list, so a
  sorted list, a reversed list and a shuffled list go through merges of the same lengths.
- **Space: O(n)** extra memory, because every merge builds a new list.

Compare `largest` from the lesson on recursion that branches. Its tree of calls was the same, but a call did
one comparison of its own, so all the calls together cost O(n). Here the own step of a call is a merge, which
costs as much as its list is long.

::: quiz
A merge moves every value of its two input lists once. Merge sort is run on a list of 1 000 000 values. About
how many moves do all of its merges make together?

- [ ] About 1 000 000: every value is moved once :: Once in every merge that it takes part in. A value is merged into a list of 2, that list into a list of 4, and so on. In how many merges does one value take part?
- [x] About 20 000 000 :: Right. Halving a million reaches 1 after about 20 halvings, so there are about 20 levels of merges, and the merges of one level move all the million values once.
- [ ] About 2 000 000: the levels get cheaper on the way down, a million, half a million, a quarter :: One merge gets cheaper on the way down, but each level has twice as many merges as the level above it. Add up a whole level.
- [ ] About 500 000 000 000: every value meets every other :: That is n²/2, the cost of looking for the smallest value again and again. A merge never compares a value with one that has been moved already.
:::

## Stable: what a sort does with ties

A sort is **stable** when items with equal keys come out in the order in which they went in. The lesson on
sorting and binary search told you that Python's sort is stable. Now you can see where that comes from: the
tie rule of the merge.

Everything in `left` stood before everything in `right` in the list that was split. When the two fronts are
equal, `left[i] <= right[j]` takes the one from `left`, so the item that stood first stays first. With `<` in
place of `<=`, the merge would take the front of `right` on a tie. The result would still be sorted, but equal
items would have changed places: the sort would not be stable.

With plain numbers nobody can tell the difference: one 5 is as good as another. It matters when the items are
records and the key is only a part of each record. A shop logs its orders as they arrive. After a stable sort
by customer, the orders of each customer are still in order of time:

```text
in order of arrival          after a stable sort by customer
09:00  Kim                   09:05  Ali
09:05  Ali                   09:40  Ali
09:20  Kim                   09:00  Kim
09:40  Ali                   09:20  Kim
```

That is how a stable sort puts data in order by two keys in two passes: **sort by the less important key
first, then by the more important one.** The second pass decides the main order, and wherever it meets a tie
it keeps what the first pass left there. A sort that is not stable would be free to put 09:40 before 09:05.

Python's `sorted` and `list.sort` are a stable merge sort with one refinement: it first looks for stretches of
the input that are in order already and merges those, which makes it fast on data that is nearly sorted.

::: quiz
This `merge` is the last step of a merge sort: `left` holds the sorted first half of a list and `right` the
sorted second half. Its comparison says `<` where the usual version says `<=`. What does that do to the sort?

```python
def merge(left, right):
    out = []
    i, j = 0, 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]
```

- [ ] The result is no longer sorted :: Equal values may stand in either order in a sorted list. Check a tie: whichever of the two equal fronts is moved first, the output stays in order.
- [ ] Nothing at all: equal items cannot be told apart :: Equal numbers cannot. But a sort often compares only a key of each item, such as the customer of an order, and two items with equal keys can be different things.
- [x] It still sorts, but it is no longer stable :: Right. On a tie the front of `right` is moved first, although everything in `right` stood behind everything in `left` in the list that was split. Items with equal keys change places.
- [ ] The loop can run for ever when values are equal :: Every round moves one front and advances one position, whatever the comparison says. The loop ends after at most len(left) + len(right) rounds.
:::

## Quicksort: partition, then sort both sides

Merge sort splits without looking and does its work afterwards, in the merge. **Quicksort** turns that round:
it does its work first, while it splits, and has nothing to do afterwards.

1. **Pick a pivot**: one value of the list. Here it is always the last one.
2. **Partition**: rearrange the list so that every value smaller than the pivot is on its left and every other
   value is on its right. The pivot is then in its final place.
3. **Sort both sides**, with two calls of the same function. Nothing is left to join.

The partition works **in place**: inside the list it was given, by swapping, without building a second list.
The scheme used here keeps a boundary `i`: the positions before `i` hold the values that were found to be
smaller than the pivot. A second position `j` walks from left to right over every value but the pivot. When
`nums[j]` is smaller than the pivot, it is swapped with `nums[i]`, and the boundary moves one step to the
right. At the end the pivot is swapped with `nums[i]`, which puts it between the two sides.

On `[8, 3, 9, 1, 7, 5]`, with the pivot 5:

| `j` | `nums[j]` | smaller than 5? | the list afterwards | `i` afterwards |
|---|---|---|---|---|
| 0 | 8 | no | 8 3 9 1 7 5 | 0 |
| 1 | 3 | yes: swap with position 0 | 3 8 9 1 7 5 | 1 |
| 2 | 9 | no | 3 8 9 1 7 5 | 1 |
| 3 | 1 | yes: swap with position 1 | 3 1 9 8 7 5 | 2 |
| 4 | 7 | no | 3 1 9 8 7 5 | 2 |
| end | | the pivot: swap with position 2 | 3 1 5 8 7 9 | |

The result is `3 1 | 5 | 8 7 9`. Neither side is sorted, and that is fine: the 5 stands where it will stand
in the sorted list, and no value will ever have to cross it.

```python
def partition(nums, lo, hi):
    pivot = nums[hi]                           # 1. pick a pivot: the last value of the stretch
    i = lo                                     #    the boundary: the smaller values are before it
    for j in range(lo, hi):                    # 2. partition: walk over every value but the pivot
        if nums[j] < pivot:
            nums[i], nums[j] = nums[j], nums[i]
            i += 1
    nums[i], nums[hi] = nums[hi], nums[i]      #    the pivot goes between the two sides
    return i                                   #    its final position

def quick_sort(nums, lo, hi):                  # sorts nums[lo] to nums[hi], both included
    if lo >= hi:                               # base case: fewer than two values
        return
    p = partition(nums, lo, hi)
    quick_sort(nums, lo, p - 1)                # 3. sort both sides;
    quick_sort(nums, p + 1, hi)                #    the pivot stays where it is
```

`quick_sort(nums, 0, len(nums) - 1)` sorts the whole list and returns nothing, like `nums.sort()`.

Now partition a list yourself.

::: hand show=nums mark=nums[i]
Partition this list in place around its last value, the pivot 5. The marker `i` is the boundary: the cells
before it hold the values that were found to be smaller than the pivot. Walk over the values from left to
right. Every time you come to a value that is smaller than the pivot, swap it with the value at the boundary
(click the two cells); the boundary then moves one cell to the right. A value that is not smaller stays where
it is. When the walk arrives at the pivot, swap the pivot with the value at the boundary, and press Done.

```python
nums = [7, 2, 9, 4, 8, 3, 5]
last = len(nums) - 1
pivot = nums[last]
i = 0
for j in range(last):
    if nums[j] < pivot:
        nums[i], nums[j] = nums[j], nums[i]  #! swap nums[i], nums[j]
        i += 1
nums[i], nums[last] = nums[last], nums[i]  #! swap nums[i], nums[last]
```

Four swaps gave `2 4 3 | 5 | 8 9 7`. On the right side the 7, the 9 and the 8 have changed their order,
although none of them was compared with another: a swap carries a value across others without looking at
them. If two of those values were records with equal keys, their order could change too, which is why
quicksort is not stable.
:::

::: predict
`partition` rearranges the values from `nums[lo]` to `nums[hi]` around the last of them and returns a
position. What does the program print?

```python
def partition(nums, lo, hi):
    pivot = nums[hi]
    i = lo
    for j in range(lo, hi):
        if nums[j] < pivot:
            nums[i], nums[j] = nums[j], nums[i]
            i += 1
    nums[i], nums[hi] = nums[hi], nums[i]
    return i

nums = [6, 1, 8, 3, 9, 4]
print(partition(nums, 0, 5), nums)
```

The pivot is 4. The walk swaps the 1 with the 6, then the 3 with the 6, which had moved to position 1, and at
the end the pivot with the 8 at the boundary, position 2. The function returns 2: two values are smaller than
4, so position 2 is where the 4 belongs. If you wrote a list that is sorted all the way, look again at what a
partition promises: smaller values on the left, the others on the right, and nothing about the order inside
either side.
:::

## Quicksort's cost depends on the pivots

Partitioning a stretch of m values costs m - 1 comparisons: O(m). What the whole sort costs depends on where
the pivots land.

- **A pivot that lands near the middle** leaves two sides of about half the length. That is the tree of merge
  sort again: about log₂ n levels, and the partitions of one level cost about n between them. **O(n log n).**
- **A pivot that is the largest or the smallest value of its stretch** leaves one side empty and all the
  other values on the other side. If that happens every time, the stretches have n, n - 1, n - 2 values and
  so on: n levels and about n²/2 comparisons. **O(n²)**, as slow as looking for the smallest value again and
  again.

With the last value as the pivot, the second case is easy to hit: hand over a list that is **already
sorted**. The last value is the largest, the partition moves nothing, and the next stretch is one value
shorter. A list in descending order is as bad. On values in random order the pivots land well enough, and the
average cost is O(n log n). So real quicksorts do not take the last value. They take the value at a random
position, or the middle one of three values, so that a sorted input is no longer the bad case.

Run it: this version returns the number of comparisons it made. Then replace `list(range(n))` by
`list(range(n, 0, -1))`, a list in descending order.

```python run
import random

def quick_sort(nums, lo, hi):
    if lo >= hi:
        return 0
    pivot = nums[hi]
    i = lo
    for j in range(lo, hi):
        if nums[j] < pivot:
            nums[i], nums[j] = nums[j], nums[i]
            i += 1
    nums[i], nums[hi] = nums[hi], nums[i]
    return (hi - lo) + quick_sort(nums, lo, i - 1) + quick_sort(nums, i + 1, hi)

n = 400
shuffled = list(range(n))
random.Random(1).shuffle(shuffled)
for name, nums in (("shuffled", shuffled), ("already sorted", list(range(n)))):
    print(f"{name}: {quick_sort(nums, 0, n - 1)} comparisons")
```

For 400 values, n × log₂ n is about 3 500 and n²/2 is 80 000.

**Memory.** Quicksort needs no second list. Its only extra memory is the stack of waiting calls: about log₂ n
frames when the pivots are good, and n frames in the worst case.

**A partition without the sort.** To find only the value that would stand at one given position of the sorted
list, partition once and look where the pivot has landed: the position you want lies on one side of it, so
only that side has to be partitioned again. This is called **quickselect**, and on average it takes O(n) time.

::: quiz
A quicksort always takes the last value of a stretch as its pivot. On which of these lists of 1 000 different
values does it make the most comparisons?

- [ ] A list in random order :: Random order is the good case: most pivots land somewhere in the middle part of their stretch, and both sides shrink quickly.
- [x] A list that is already sorted :: Right. The last value is the largest every time, so one side gets all the other values and the other side is empty: 999 comparisons, then 998, then 997, about 500 000 in all.
- [ ] A list whose last value is its median, the middle value of the sorted order :: That pivot cuts the list into two halves, which is the best a pivot can do. Look for the input on which every pivot does the worst.
- [ ] None of them: a sort of 1 000 values costs about the same on every input :: That is true of merge sort, whose tree depends only on the length of the list. In quicksort the pivots decide how long the two sides are.
:::

## Side by side

| | merge sort | quicksort |
|---|---|---|
| the three steps | split, sort the halves, merge | pick a pivot, partition, sort both sides |
| where the work is done | after the calls, in the merge | before the calls, in the partition |
| time | O(n log n) on every input | O(n log n) on average, O(n²) when the pivots are bad |
| extra memory | O(n) for the merged lists | in place: only the waiting calls, O(log n) on average |
| stable | yes, when a tie goes to the left half | no |

In an interview you would say: "merge sort is O(n log n) on every input and stable, but it needs O(n) extra
memory; quicksort sorts in place and is O(n log n) on average, but O(n²) with bad pivots, and it is not
stable".

::: note Coming from Java or C++
Both libraries make the choice in this table for you. Java sorts arrays of plain numbers with a quicksort
that uses two pivots: for numbers nobody can see whether a sort is stable, and working in place saves memory.
It sorts arrays and lists of objects with a stable merge sort of the same kind as Python's, because for
records stability matters. In C++, `std::sort` is in practice a quicksort with safeguards against the worst
case and is not stable, and `std::stable_sort` is a merge sort.
:::

## Your turn

::: arrange
Build a quicksort that makes new lists and swaps nothing. It shows the three steps in their plainest form:
take the last value as the pivot, split the other values into the smaller ones and the rest, sort both
groups, and put the pivot between them.

```python
def quick_sort(nums):
    if len(nums) <= 1:
        return nums
    pivot = nums[-1]
    smaller = [x for x in nums[:-1] if x < pivot]
    rest = [x for x in nums[:-1] if x >= pivot]
    return quick_sort(smaller) + [pivot] + quick_sort(rest)

print(quick_sort([6, 1, 8, 3, 9, 4]))
```
:::

::: exercise lsort01 complete
A merge sort that counts while it sorts. The recursion is written for you. Fill in the comparison of the two
fronts, with its tie rule, and the line that counts.
:::

::: exercise lsort02 write
Now a partition on your own, with three groups in place of two. Decide first which stretches of the list
your positions keep apart, and what each of the three cases does to them.
:::

::: explain
Merge sort and quicksort both sort n values in O(n log n) time on average. Give one reason to choose merge
sort and one reason to choose quicksort.
---
Merge sort is O(n log n) on every input, and it is stable: items with equal keys keep their order, which
matters when records are sorted by one key after another. Quicksort sorts in place, so it needs no second
list of n values, only the stack of its calls. Its risks are the O(n²) worst case when the pivots are bad,
for example a sorted input with the last value as the pivot, and that it is not stable.
:::

## How to recognise it

For real work you call `sorted` and do not choose between these two. What you take from this lesson into
other problems is their parts.

- **Two inputs that are sorted already**, and one sorted output or a question about pairs with one item from
  each: merge them with two positions, in O(n + m). Sorting everything again would throw their order away.
- **"Keep ties in their original order"**, or an order by two rules of different importance: rely on
  stability, and sort by the less important rule first.
- **"Rearrange in place so that one kind comes before the other"**: a partition with a boundary and swaps,
  in one pass and without extra memory.
- **An interviewer asks what sorting costs and why**: split, sort the halves, merge; log n levels with n
  steps on each.

A partition does not keep the order inside its groups, so it is the wrong tool when that order matters. And
when all you need is the data in order, do not write a sort at all.

Next, use it under the clock in the gym: py08 (Sorting Records with Keys) puts records in order by several
keys and leans on stability, and alg47 (k-th Largest Element) is where an interviewer expects a sentence
about quickselect after your answer with a heap.
