Questions for the placement check: can the learner already use a stack for what is still open or still waiting,
and a deque kept in order for the best value of a moving window?

::: predict
What does this print?

```python
nums = [3, 1, 4, 2]
stack = []
out = [0] * len(nums)
for j, x in enumerate(nums):
    while stack and nums[stack[-1]] < x:
        out[stack.pop()] = x
    stack.append(j)
print(out, stack)
```

The stack holds the positions that still wait for a larger value. The 4 is larger than both values before it,
so positions 1 and 0 are popped and get 4. Nothing larger comes after the 4 or after the 2, so their positions
are still on the stack at the end and their entries stay 0.
:::

::: quiz
A window of k values slides over a list of n values, one place at a time. After every move the program needs
the smallest value in the window. What is the lowest total cost that a well-chosen structure allows?

- [ ] O(n k): when the smallest value leaves the window, the window has to be searched again :: That is the cost of recomputing. A structure can keep the next candidates ready, so that nothing is searched.
- [ ] O(n), by updating the minimum as you would update a sum: take off what leaves, add what enters :: A sum can be corrected because subtracting undoes adding. Nothing undoes a minimum: when the smallest value leaves, the old minimum does not say what the next smallest is.
- [x] O(n), with a deque of candidates whose values rise from front to back :: Each value is appended once and removed at most once, and the front of the deque is always the smallest value of the window.
- [ ] O(n log k), with a heap of the values in the window: nothing can be faster :: A heap works at that cost, but it is not the limit. Think about which values can never be the smallest again once a smaller value has arrived after them.
:::

::: quiz
A program reads a file in which sections open and close, and a section may lie inside another section. A
closing line does not say which section it closes: it closes the one that was opened most recently and is
still open. For every closing line the program must report the opening line that belongs to it. What should it
keep while it reads?

- [ ] A queue of the opening lines, taken from the front :: The front of a queue is the oldest open section, the outermost one. A closing line belongs to the innermost.
- [x] A stack of the opening lines that are not closed yet :: The most recent open section is the top of the stack, and when it closes, the section around it is on top again.
- [ ] A counter of the sections that are open :: A counter says how many sections are open. The report needs to know which line opened this one.
- [ ] A dict from the title of each section to the line that opened it :: A dict needs a key to look up, and the closing line does not name its section. What it needs is the most recent opening line that is still open.
:::
