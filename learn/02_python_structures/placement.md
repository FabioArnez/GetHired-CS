Questions for the placement check: does the learner already know what Python's built-in structures cost, and
which of them fits a task?

::: predict
Three structures are filled with the same four numbers, and each gives one of them back. What does this print?

```python
import heapq
from collections import deque

items = [5, 1, 4, 2]
stack = list(items)
queue = deque(items)
heap = list(items)
heapq.heapify(heap)
print(stack.pop(), queue.popleft(), heapq.heappop(heap))
```

`pop()` takes the last item of a list, which is how a list serves as a stack: 2. `popleft()` takes the first
item of a deque, the one that has been in it longest: 5. `heappop` takes the smallest item, wherever it stood
in the input: 1.
:::

::: quiz
`names` is a list of 200 000 strings, and `known` is a set that holds the same strings. Which of these lines
takes longer the more strings there are?

- [ ] `names.append("new")` :: Appending fills a spare slot at the end of the list. Nothing that is already there has to move.
- [ ] `"new" in known` :: A set computes from the string itself where to look, so it checks one slot, or a few, however many strings it holds.
- [x] `names.pop(0)` :: Right. Once the first slot is empty, every other item moves one slot to the left: 199 999 moves here. A deque does the same job in one step with `popleft()`.
- [ ] `names[-1]` :: A list stores its length, so the place of the last slot is computed, not searched for. One step.
:::

::: quiz
A list holds a million numbers in ascending order and never changes. A program must answer 100 000 questions of
the form "how many of the numbers are smaller than x?". What should it do for each question?

- [ ] Loop over the list and count the numbers that are smaller than x :: Correct, and up to a million steps for one question: about 10¹¹ steps for all of them.
- [x] Binary search for the first number that is not smaller than x :: Right. In a sorted list the position of that number is the count, and `bisect.bisect_left(nums, x)` finds it in about 20 looks.
- [ ] Build a set of the numbers once, then ask the set :: A set answers "is x one of the numbers?" in one step. It keeps no order, so it cannot say how many numbers are smaller.
- [ ] Put the numbers in a heap and pop until a number is not smaller than x :: One question may need a million pops, and the pops empty the heap, so the next question finds nothing left to ask.
:::
