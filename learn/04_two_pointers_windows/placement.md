Questions for the placement check: can the learner already replace two nested loops with two positions that
move through the data once, from both ends or as the two edges of a window?

::: predict
`nums` is sorted from small to large. What does this print?

```python
nums = [-7, -3, 1, 4, 5]
lo, hi = 0, len(nums) - 1
out = []
while lo <= hi:
    if abs(nums[lo]) > abs(nums[hi]):
        out.append(nums[lo] ** 2)
        lo += 1
    else:
        out.append(nums[hi] ** 2)
        hi -= 1
print(out)
```

The largest square belongs to the value that is furthest from zero, and in a sorted list that value stands
at one of the two ends. So every round compares the two ends, takes the larger square and moves that end
inwards. The squares come out from the largest down. `lo <= hi` lets the last value in as well: here every
single value has to be handled, not every pair.
:::

::: quiz
A list holds 1 000 000 readings. You need the sum of every stretch of 1 000 neighbouring readings. Plan A adds
up each stretch from the start with `sum(nums[i:i + 1000])`. Plan B adds up the first stretch only, and then
gets each next sum from the one before: it adds the reading that enters and subtracts the one that leaves.
About how many additions and subtractions does each plan make?

- [ ] About a million each: both have one loop over the positions :: `sum(nums[i:i + 1000])` is one line, not one step. It touches 1 000 readings every time it runs.
- [ ] About a billion each: every sum depends on 1 000 readings :: It does depend on 1 000 readings, but 999 of them also belong to the sum before. Plan B never touches those again.
- [x] Plan A about a billion, plan B about two million :: Plan A does 1 000 additions for each of about a million stretches. Plan B does two steps per stretch: one value in, one value out.
- [ ] Plan A about a million million, plan B about a billion :: That would be right if a stretch were as long as the whole list. A stretch has 1 000 readings, so plan A costs a million times 1 000.
:::

::: quiz
A list holds the lengths in minutes of n phone calls, in the order in which they were made. Every length is
positive. You want the largest number of calls in a row that together take at most 60 minutes. Which plan
needs about n steps?

- [ ] Sort the lengths, then add up the shortest calls until 60 minutes are passed :: That gives the most calls of any kind that fit into 60 minutes. "In a row" is about the order in which the calls were made, and sorting destroys that order.
- [x] Move a run along the list: add one call on the right, drop calls on the left while the total is over 60 :: Neither end of the run ever moves back, so there are at most 2n moves, and each move corrects the total with one addition or subtraction.
- [ ] For every call, add up the calls that follow it until the total passes 60 :: Correct, but every start adds up its run from the beginning. When many calls fit into 60 minutes, that is about n²/2 additions.
- [ ] One position at each end of the list: while the total is over 60, the end with the longer call moves inwards :: Which end to give up is a guess, and it can be the wrong one. On the calls 6, 5, 58, 4 this drops 6, then 5, then 58, and keeps one call, although 6 and 5 fit together.
:::
