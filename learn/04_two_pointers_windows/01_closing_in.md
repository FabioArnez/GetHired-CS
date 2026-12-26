+++
id = "two1"
title = "Two pointers: close in from both ends"
minutes = 40
tier = "core"
requires = ["cost1", "pyds6"]
leads_to = ["alg10", "alg09"]
summary = "Replace 'try every pair' on sorted data with two positions that start at the ends and move towards each other."
+++

**After this lesson you can** replace "try every pair" on sorted data, or on a sequence that is compared end
against end, with two positions that start at the two ends and move towards each other, in O(n) time and O(1)
extra space, and say why no answer is skipped.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
A list is sorted from small to large: `[1, 3, 4, 6, 9, 12]`. You are looking for the two values with the
largest sum that is still at most 10. You add the smallest value and the largest: 1 + 12 = 13, which is too
much. Which other pairs does that single addition rule out?

- [ ] None. Every pair has to be added up before you know :: That is what two nested loops do. But the list is sorted, so you did not add any two values: one is the smallest of all and the other the largest. What does that say about their other partners?
- [x] Every other pair that contains 12 :: Yes. 12 was too much even with the smallest value in the list. Every other partner is larger, so the sum is larger still. Four more pairs are settled without being added up.
- [ ] Every other pair that contains 1 :: Give 1 a smaller partner than 12 and the sum goes down: 1 + 9 is 10, which is allowed. Ask which of the two values cannot be helped by a change of partner.
- [ ] Every pair. If the two ends do not fit, nothing fits :: 1 + 3 is 4, far below 10. One sum that is too large says something about one of its two values, not about the whole list.
:::

## The slow way: try every pair

The problem of this lesson: *`nums` is sorted from small to large. Return the largest sum of two of its values
(at two different positions) that is at most `limit`, or `None` if no pair fits.* The plain solution adds up
every pair:

```python
def best_pair_slow(nums, limit):
    best = None
    for j in range(len(nums)):
        for i in range(j):                  # every position before j
            s = nums[i] + nums[j]
            if s <= limit and (best is None or s > best):
                best = s
    return best
```

It is correct. Its cost is the problem. The cost lesson counted the pairs of n items: there are n × (n − 1) / 2
of them, so this is O(n²).

| n | pairs to add up |
|---|---|
| 1 000 | 499 500 |
| 100 000 | about 5 000 000 000 |

Nothing in these two loops uses the fact that the list is sorted. They would do the same work on a shuffled
list. Sorted order is information, and the opening question showed what it is worth: one addition settled five
pairs.

Run both versions. Then change `2000` to `4000` and run again: the slow one takes about four times as long,
the fast one about twice. The next two sections explain how the fast one works.

```python run
import random
import time

def best_pair_slow(nums, limit):
    best = None
    for j in range(len(nums)):
        for i in range(j):
            s = nums[i] + nums[j]
            if s <= limit and (best is None or s > best):
                best = s
    return best

def best_pair_sum(nums, limit):
    lo, hi = 0, len(nums) - 1
    best = None
    while lo < hi:
        s = nums[lo] + nums[hi]
        if s > limit:
            hi -= 1
        else:
            if best is None or s > best:
                best = s
            lo += 1
    return best

rng = random.Random(1)
nums = sorted(rng.randrange(10**9) for _ in range(2000))
for f in (best_pair_slow, best_pair_sum):
    start = time.perf_counter()
    answer = f(nums, 10**9)
    print(f"{f.__name__}: answer {answer} in {(time.perf_counter() - start) * 1000:.2f} ms")
```

## What one look settles

Here are all 15 sums for `[1, 3, 4, 6, 9, 12]`. Each row belongs to one value and shows it with every larger
partner.

| | 3 | 4 | 6 | 9 | 12 |
|---|---|---|---|---|---|
| **1** | 4 | 5 | 7 | 10 | 13 |
| **3** | | 7 | 9 | 12 | 15 |
| **4** | | | 10 | 13 | 16 |
| **6** | | | | 15 | 18 |
| **9** | | | | | 21 |

The list is sorted, so the sums grow along every row from left to right, and down every column. Now look for
the largest sum that is at most 10, starting in the top right corner. That corner is the smallest value with
the largest.

- 1 + 12 = 13 is too much. Everything below it in the column of 12 is larger. The whole column is settled:
  cross out 12.
- The corner is now 1 + 9 = 10. It fits. Everything to its left in the row of 1 is smaller, so 1 has no
  better partner. The whole row is settled: note 10 and cross out 1.
- 3 + 9 = 12 is too much. Cross out the column of 9.
- 3 + 6 = 9 fits. Cross out the row of 3.
- 4 + 6 = 10 fits. Cross out the row of 4. Only the value 6 is left, and one value is not a pair.

Five additions have dealt with 15 pairs. Every cell of the table lies in a row or a column that was crossed
out, so no pair was skipped: each one was either added up, or ruled out together with its whole row or column.

## The pattern: look at the two ends, move the one that is finished

In code, the corner of the table is a pair of positions. A **pointer** in this lesson is a variable that holds
a position in a list: in Python, an ordinary integer index. `lo` starts at the first position and `hi` at the
last, so `nums[lo]` is the smallest value still in play and `nums[hi]` is the largest. The loop repeats two
steps:

1. **Look at the two ends.** Add `nums[lo]` and `nums[hi]`.
2. **Move the one that is finished.** The look shows that one of the two positions cannot be part of any
   better answer. Move that pointer one step inwards. The other pointer stays where it is.

The loop runs `while lo < hi`, because a pair needs two different positions.

```python
def best_pair_sum(nums, limit):
    lo, hi = 0, len(nums) - 1         # one pointer at each end
    best = None
    while lo < hi:                    # a pair needs two different positions
        s = nums[lo] + nums[hi]       # 1. look at the two ends
        if s > limit:
            hi -= 1                   # 2. nums[hi] is finished: too much with every partner left
        else:
            if best is None or s > best:
                best = s
            lo += 1                   # 2. nums[lo] is finished: this was its largest partner
    return best
```

Each move needs a reason, and both reasons come from the sorted order:

- **The sum is too much, so `hi` is finished.** `nums[lo]` is the smallest value between the pointers. If
  `nums[hi]` is too much with its smallest partner, it is too much with every other partner.
- **The sum fits, so `lo` is finished.** `nums[hi]` is the largest value between the pointers. So this sum is
  the largest that `nums[lo]` can reach. It has been noted, and no other partner gives more.

Both reasons speak only about the partners between the pointers. That is enough: a position outside them was
left behind in an earlier round, for one of these two reasons, so it has nothing better to offer either. This
is the whole argument for "no answer is skipped". A pair that the loop never adds up contains a position that
was left behind, and at that moment the loop knew that the position could not improve the answer.

Here is the loop on `[1, 3, 4, 6, 9, 12]` with `limit = 10`, one row per round. It is the walk through the
table above.

| `lo` | `hi` | `nums[lo] + nums[hi]` | decision | `best` afterwards |
|---|---|---|---|---|
| 0 | 5 | 1 + 12 = 13 | too much: `hi` moves | `None` |
| 0 | 4 | 1 + 9 = 10 | fits: note it, `lo` moves | 10 |
| 1 | 4 | 3 + 9 = 12 | too much: `hi` moves | 10 |
| 1 | 3 | 3 + 6 = 9 | fits: `lo` moves | 10 |
| 2 | 3 | 4 + 6 = 10 | fits: `lo` moves | 10 |
| 3 | 3 | | the pointers have met: stop | 10 |

Now step through the same loop on another list. The shaded cells are the values still in play. Before each
move the view stops and asks where the pointer will be.

::: trace span=nums[lo..hi]
Every round, one end of the shaded stretch falls away and never comes back.

```python
nums = [2, 3, 5, 8, 11, 14]
limit = 12
lo, hi = 0, len(nums) - 1
best = None
while lo < hi:
    s = nums[lo] + nums[hi]
    if s > limit:
        hi -= 1  #? hi
    else:
        if best is None or s > best:
            best = s
        lo += 1  #? lo
print(best)
```

Six values and five rounds: each round put one position aside for good. Many pairs were never added up. 3 + 14
is one of them: 14 was already too much with 2, so there was no need.
:::

::: quiz
This version says `lo <= hi` where the correct one says `lo < hi`. What does `best_pair_sum([2, 5, 20], 11)`
return?

```python
def best_pair_sum(nums, limit):
    lo, hi = 0, len(nums) - 1
    best = None
    while lo <= hi:
        s = nums[lo] + nums[hi]
        if s > limit:
            hi -= 1
        else:
            if best is None or s > best:
                best = s
            lo += 1
    return best
```

- [ ] `7`, the sum of 2 and 5 :: That is what the correct version returns. Here, after 2 + 5, both pointers stand on position 1 and `lo <= hi` lets the loop run once more. Which two values does it add then?
- [ ] `22` :: 2 + 20 = 22 is the first sum the loop looks at. It is over the limit, so it is never stored in `best`.
- [x] `10` :: Yes. With both pointers on position 1 the loop adds 5 + 5 = 10, which fits, and so it reports a pair that uses one value twice. `lo < hi` stops before the pointers share a position.
- [ ] It raises `IndexError` :: No index leaves the list: the last round reads position 1 twice. The result is a wrong answer without an error, which is harder to notice than a crash.
:::

## Sorted order is what makes a move safe

Both reasons began with "`nums[lo]` is the smallest" or "`nums[hi]` is the largest". Take the order away and
the reasons are gone, but the loop still runs.

::: predict
`best_pair_sum` returns the largest sum of two values that is at most `limit`, and it is written for a sorted
list. This program calls it on a list that is not sorted, and then on a sorted copy. Trace both calls. What is
printed?

```python
def best_pair_sum(nums, limit):
    lo, hi = 0, len(nums) - 1
    best = None
    while lo < hi:
        s = nums[lo] + nums[hi]
        if s > limit:
            hi -= 1
        else:
            if best is None or s > best:
                best = s
            lo += 1
    return best

data = [6, 3, 12, 5, 9]
print(best_pair_sum(data, 12), best_pair_sum(sorted(data), 12))
```

On the unsorted list the first look is 6 + 9 = 15. That is too much, so the loop puts the 9 aside for good.
The move assumes that 6 is the smallest partner 9 could get. Here it is not: 3 + 9 = 12 is the best pair, and
the loop never looks at it. It returns 11 (6 + 5) and raises no error. On the sorted copy `[3, 5, 6, 9, 12]`
it finds 12. As with binary search, the walk on unsorted data gives a wrong answer, not an error.
:::

## What it costs

- **Time:** every round moves exactly one pointer one step inwards. The pointers start n − 1 steps apart and
  the loop ends when they meet, so the loop runs n − 1 times: **O(n)**.
- **Space:** two positions and one sum, whatever the length of the list: **O(1)** extra memory.

If the data is not sorted yet, sorting comes first. Then the total is O(n log n), because the sort costs more
than the walk, and `sorted` builds a copy: O(n) extra memory.

Say it like this in an interview: "trying every pair is O(n²). The list is sorted, so I can put one pointer at
each end and move one of them per step: O(n) time and O(1) extra space."

::: quiz
A sorted list has n values, and n is at least 2. How many times does the body of this `while` loop run?

```python
lo, hi = 0, len(nums) - 1
best = None
while lo < hi:
    s = nums[lo] + nums[hi]
    if s > limit:
        hi -= 1
    else:
        if best is None or s > best:
            best = s
        lo += 1
```

- [ ] About n / 2 times, because the pointers meet in the middle :: They would meet in the middle if both moved in every round. Here each round moves one pointer, by one step. Count the steps between the two pointers at the start.
- [ ] About n² / 2 times, because two pointers visit every pair :: Not visiting every pair is the point of the loop. Neither pointer ever moves back, so each of them passes a position at most once.
- [ ] About log₂ n times, because the range shrinks as in binary search :: Binary search throws away half of the range in each round. This loop puts aside one position per round.
- [x] Exactly n − 1 times, wherever the pointers meet :: Right. The gap between the pointers starts at n − 1 and shrinks by exactly one per round, whichever pointer moves. They can meet anywhere, even at one end of the list.
:::

## Two pointers or a set?

The lesson on "seen before" (hash1) also answered questions about pairs in one pass. It kept a set of the
values passed so far and, standing at a value `x`, asked the set for the one value that would complete a pair
with `x`. The two techniques pay in different ways:

| | a set of what was seen | two pointers from the ends |
|---|---|---|
| the data must be | in any order | sorted |
| time | O(n) | O(n), after O(n log n) if you have to sort first |
| extra space | O(n) | O(1) |
| questions it can answer | exact ones: "is the value that completes `x` there?" | exact ones, and also "at most", "at least", "closest", "how many" |

Look at the last row. A set must be asked for one exact value. "The largest sum that is at most 10" names no
exact partner for `x`: anything up to `10 - x` could be the best one. Sorted order lets one look speak for all
partners at once, and a set cannot do that.

::: quiz
A list of 5 million values is sorted from small to large, and the machine has almost no free memory. You need
the largest sum of two of the values that is at most a given limit. Which plan fits?

- [ ] One pass with a set of the values seen so far :: A set of 5 million values is the memory you do not have. And what would you ask it? "At most" does not name one exact partner to look up.
- [ ] Two nested loops that stop early when a sum is over the limit :: Stopping early saves some work. But when most pairs fit, the loops still add up about n² / 2 of them, which is more than 10¹³ additions here.
- [x] One pointer at each end, moving one of them inwards per step :: Yes. The order is already there, so the walk costs O(n) time and O(1) extra space.
:::

## Ends that belong together: no sorting needed

Sorted order was the reason that one look could finish a position. Some questions hand you the pairing
directly: the first item belongs with the last, the second with the second last, and so on. Then the data does
not have to be sorted at all.

A worked example. *Does a sequence read the same from left to right and from right to left?* `[7, 3, 9, 3, 7]`
does, and so does the word `"level"`.

```python
def reads_same(seq):
    lo, hi = 0, len(seq) - 1          # one pointer at each end
    while lo < hi:
        if seq[lo] != seq[hi]:        # 1. look at the two ends
            return False
        lo += 1                       # 2. both are finished: each has met its only partner
        hi -= 1
    return True
```

The rule is the same as before: move what is finished. Here every position has exactly one partner, its mirror
image. After one look both positions have met their only partner, so both pointers move. `lo < hi` is the
right condition again: when the length is odd, the middle item has no partner and needs no look.

**What it costs.** The loop runs at most n // 2 times: O(n) time and O(1) extra space. `seq == seq[::-1]`
gives the same answer in one line, but the slice builds a reversed copy: O(n) extra space. In an interview,
say the one-liner and write the loop when you are asked for O(1) extra space. The cost lesson reversed a list
in place with the same walk: swap the two ends, move both pointers inwards.

::: predict
This version also counts its looks. What does the program print?

```python
def reads_same(seq):
    lo, hi = 0, len(seq) - 1
    looks = 0
    while lo < hi:
        looks += 1
        if seq[lo] != seq[hi]:
            return False, looks
        lo += 1
        hi -= 1
    return True, looks

print(reads_same([7, 3, 9, 3, 7]), reads_same([7, 3, 9, 4, 3, 7]))
```

Five values make two pairs: 7 with 7 and 3 with 3. Then both pointers stand on the middle 9, `lo < hi` is
false, and the 9 is never compared with anything. If you wrote 3 looks, you compared the 9 with itself. Six
values make three pairs, and the third one, 9 with 4, differs: the function returns `False` at its third look.
:::

::: note Coming from Java or C++
The loop is the one you would write in Java or C++, and "pointer" means an index here, never an address.
Three details differ. Python has no `lo++`: write `lo += 1`. `lo, hi = 0, len(nums) - 1` assigns both names
in one line. And a negative index does not fail: `nums[-1]` is the last item. A pointer that slips below 0
reads from the other end of the list and gives a wrong answer, where Java would throw an exception.
:::

## Your turn

::: arrange
A shop delivers for free from 12 euros. The prices are sorted, and the program prints the smallest sum of two
prices that reaches 12. Decide which pointer is finished when the sum is too small, and which one when it is
large enough.

```python
prices = [1, 4, 6, 9, 13]
lo, hi = 0, len(prices) - 1
best = prices[-1] + prices[-2]
while lo < hi:
    if prices[lo] + prices[hi] < 12:
        lo += 1
    else:
        best = min(best, prices[lo] + prices[hi])
        hi -= 1
print(best)
```
:::

::: exercise ltwo01 complete
A mirror check that counts where `reads_same` stops at the first difference. The loop and its two pointers are
written for you. Fill in the look at the two ends, and the move.
:::

::: exercise ltwo02 write
Now the whole walk on your own, on sorted data, with a count in place of a best sum. Before you write, decide
what one look at the two ends tells you about all the pairs of one position.
:::

::: explain
A sorted list is searched with one pointer at each end for the largest sum of two values that is at most
`limit`. The sum of the two ends is over the limit, and the loop moves `hi` one step inwards. Why can no
answer be lost by that move? And why does the same reasoning fail on a list that is not sorted?
---
`nums[lo]` is the smallest value between the pointers. If `nums[hi]` is over the limit with that partner, it
is over the limit with every other partner that is left, so no pair that contains `hi` can be an answer and
leaving it loses nothing. In an unsorted list `nums[lo]` need not be the smallest partner: a smaller value
further in could still fit with `nums[hi]`, and the move would skip that pair.
:::

## How to recognise it

Think "one pointer at each end" when the input is sorted, or you are allowed to sort it, and the question is
about two values together: a sum that is at most, at least or closest to something, or a count of such pairs.
The second signal is a comparison of the two ends themselves: "reads the same both ways", "mirror image",
"reverse in place". The words "O(1) extra space" in a question about pairs point the same way: a set is not
allowed, so the order has to do the work.

It does not apply when a look at the two ends cannot finish either of them. *Find two values that differ by
exactly `d`* is such a case. If the two ends differ by more than `d`, the small end could still be right with
a smaller partner, and the large end could still be right with a larger one. Neither is finished, so there is
no safe move. And when the answer needs the original positions of unsorted data, sorting loses them: use the
set or dict of the hashing module.

Next, use it under the clock in the gym: alg10 is the walk from both ends with an exact target, alg09 is the
mirror check with a twist at the first mismatch.
