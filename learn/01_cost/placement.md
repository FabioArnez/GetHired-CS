Questions for the placement check: can the learner already count steps, spot a loop hidden inside one line, and
judge from the size of n which costs are affordable?

::: predict
`work` counts how often its innermost line runs. Work out the three numbers this prints.

```python
def work(n):
    steps = 0
    for i in range(n):
        size = n
        while size > 1:
            size = size // 2
            steps += 1
    return steps

print(work(4), work(8), work(16))
```

The inner loop halves `size` until it is 1: two rounds for 4, three for 8, four for 16. That is log₂ n rounds,
and the outer loop repeats them n times. So the line runs n × log₂ n times: 4 × 2, then 8 × 3, then 16 × 4.
:::

::: quiz
What is the worst-case time complexity of `is_sorted`, with n the length of `nums`?

```python
def is_sorted(nums):
    for i in range(len(nums)):
        if nums[i] > min(nums[i:]):
            return False
    return True
```

- [ ] O(n): there is one loop :: One loop is written, but count what one round does. `nums[i:]` copies the rest of the list, and `min` reads all of that copy.
- [ ] O(1): it returns as soon as two items are out of order :: That is the best case. The worst input is a list that is in order already: the function has to go through every round before it can return `True`.
- [ ] O(n log n): the slices get shorter every round :: A log appears when the work is halved from round to round. These slices lose one item per round, so their lengths add up to about n²/2.
- [x] O(n²): every round walks the rest of the list :: Right. The slice and `min` each go over n - i items, and on a sorted list no round returns early: n + (n - 1) + ... + 1 steps, about n²/2.
:::

::: quiz
A problem statement says `1 <= n <= 2 000`. Your solution will be written in Python and should finish within a
second or two. Which of these costs is the most expensive one that is still fast enough?

- [ ] O(2ⁿ): n is small, so trying every subset is fine :: 2²⁰⁰⁰ is a number with more than 600 digits. Trying every subset stops being possible at about n = 25.
- [ ] O(n³) :: 2 000³ is 8 × 10⁹ steps. At the 10⁷ to 10⁸ simple steps per second that Python manages, that takes minutes.
- [x] O(n²) :: Right. 2 000² is 4 × 10⁶ steps, well under what Python does in a second. A limit of a few thousand often means that a quadratic solution is what the author had in mind.
- [ ] O(n log n): anything above that is too slow :: Whether a cost is too slow depends on n. Work out n² for n = 2 000 and compare it with the 10⁷ to 10⁸ simple steps that Python manages per second.
:::
