Questions for the placement check: does the learner already know how a heap works inside, and the two standard
ways to use one?

::: quiz
A min-heap with 12 items is stored in a list, level by level, as `heapq` does it. Where are the children and
the parent of the item at index 4?

- [ ] Children at indices 8 and 9, parent at index 2 :: Those are the formulas for a list that is numbered from 1: children at 2i and 2i + 1, parent at i // 2. A Python list starts at index 0, which shifts everything by one.
- [x] Children at indices 9 and 10, parent at index 1 :: Right. The children of index i are at 2i + 1 and 2i + 2, and its parent is at (i - 1) // 2, rounded down.
- [ ] Children at indices 5 and 6, parent at index 3 :: Those are its neighbours in the list. The list holds the tree level by level, so the children of an item lie about twice as far from the start as the item itself.
- [ ] Children at indices 9 and 10, parent at index 2 :: The children are right. For the parent, (4 - 1) / 2 is 1.5, and the division rounds down, not up.
:::

::: predict
`h` is a list that `heapq` keeps as a heap. What does this print?

```python
import heapq

h = [2, 7, 3, 9, 8, 5]
smallest = heapq.heappop(h)
print(smallest, h)
```

The pop returns the root, 2. The last item, 5, is moved to the top and sinks: its children are 7 and 3, and it
swaps with 3, the smaller one. At index 2 it has no children left, so it stops. The rest of the list does not
shift to the left, and the list is not sorted.
:::

::: quiz
A sensor sends 50 million readings, one at a time, and memory is tight. At the end the program must report the
20 largest readings. It keeps some of the readings in a heap while it reads. How many does the heap hold, and
which of them is on top?

- [ ] All 50 million, with the largest on top; at the end it pops 20 times :: That gives the right readings, but it keeps every reading in memory, and memory is what the task says is tight.
- [ ] 20 readings, with the largest of them on top :: Twenty is right. But a new reading would then be compared with the best of the twenty, and that comparison cannot say whether it belongs among them.
- [x] 20 readings, with the smallest of them on top :: Right. A new reading has to beat the worst of the best twenty, and that is the one that leaves when it is beaten. One comparison per reading, 20 items of memory.
- [ ] One reading: the largest so far :: That is enough for the single largest. Once a larger reading replaces it, the old one is forgotten, although it may be the second largest.
:::
