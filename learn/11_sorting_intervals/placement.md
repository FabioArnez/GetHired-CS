Questions for the placement check: can the learner already sweep over intervals sorted by start, and walk two
sorted lists of intervals?

::: predict
Each pair is a time slot `[start, end]`. What does this print?

```python
slots = sorted([[5, 6], [1, 9], [12, 13], [2, 3]])
far = slots[0][1]
longest_gap = 0
for start, end in slots[1:]:
    longest_gap = max(longest_gap, start - far)
    far = max(far, end)
print(longest_gap, far)
```

Sorted by start the slots are `[1, 9]`, `[2, 3]`, `[5, 6]`, `[12, 13]`. `far` is the furthest end so far: it
stays at 9 while the two short slots inside `[1, 9]` go past, so the only gap is the one from 9 to 12. If you
answered 6, you measured from the end of the slot before, `[5, 6]`, and forgot that `[1, 9]` was still
running.
:::

::: quiz
Two calendars each list the times at which one person is busy, as intervals sorted by start that do not
overlap inside a calendar. A program looks for times at which both are busy. It walks the two lists with one
position in each, compares the two current intervals, and then moves on in one of the lists. In which one?

- [ ] The list whose current interval starts first :: An interval that starts first can also end last, and then it may still overlap the next interval of the other list. Where it started says nothing about whether it is finished.
- [x] The list whose current interval ends first :: Right. Every later interval of the other list starts after that one has ended, so it has no partner left. The interval that ends later may still overlap what comes next in the other list.
- [ ] Both lists, every time :: Then a long interval is thrown away after its first partner, although it may overlap several intervals of the other list.
- [ ] The longer list, so that both lists run out at the same time :: The lengths of the lists do not matter. What decides is which of the two current intervals can still overlap something that is to come.
:::
