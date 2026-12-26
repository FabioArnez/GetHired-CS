Questions for the placement check: can the learner already trade memory for time with a set or a dict?

::: quiz
A list holds n integers in no particular order. You must decide whether two of them add up to a given target.
Which plan needs about n steps, not about n² ?

- [ ] Two nested loops that try every pair :: That is the n² plan: a list of n values has about n²/2 pairs.
- [ ] One loop over the values `x`, testing `target - x in nums` on the list :: `in` on a list scans it from the left. That scan sits inside a loop of n rounds, so it is n² again, only hidden.
- [x] One loop over the values `x`, asking a set of the values passed so far for `target - x` :: One pass, and a set answers each question in one step on average.
- [ ] None: without sorting first, n² is the best you can do :: Sorting helps (n log n), but a set of what you have passed does better, and needs no order at all.
:::

::: predict
What does this print?

```python
count = {}
for ch in "banana":
    count[ch] = count.get(ch, 0) + 1
print(max(count, key=count.get), count["n"])
```

The dict counts each letter: b once, a three times, n twice. `max` with `key=count.get` returns the key with the
largest count.
:::

::: quiz
A list of numbers never changes. A program must answer many questions of the form "what is the sum of the values
from position i up to position j?". What should it prepare once, before the questions arrive?

- [ ] Nothing: `sum(nums[i:j])` is a single step :: It is a single line, not a single step. Slicing and summing touch every value in the stretch, each time.
- [ ] A dict from every pair `(i, j)` to its sum :: That is about n²/2 entries to compute and store before the first question.
- [x] A list of running totals, where entry k is the sum of the first k values :: Then every answer is one subtraction: the total up to j minus the total up to i.
- [ ] A sorted copy of the list :: Sorting moves the values, and the questions are about positions.
:::
