Questions for the placement check: does the learner already picture names tied to objects, and tell a line that
changes an object from a line that builds a new one?

::: predict
Work out what this program prints.

```python
first = [7, 8]
second = first
second.append(9)
second = second + [1]
second.append(2)
print(first, second)
```

`second = first` copies nothing: both names are tied to one list, so the 9 shows through `first` as well.
`second + [1]` builds a new list, and the assignment moves the name `second` to it. From that line on the two
names are tied to different lists, and the 2 reaches only the new one.
:::

::: quiz
`data` is a list of a million numbers. Which of the lines A, B and C builds a second list of a million numbers?

```python
def count_items(nums):
    return len(nums)

other = data              # A
n = count_items(data)     # B
part = data[:]            # C
```

- [ ] Line A :: An assignment to a bare name ties one more name to the list that is already there. Nothing is copied, however long the list is.
- [ ] Line B :: A call ties the parameter `nums` to the very list that `data` is tied to. The function works on that list, not on a copy of it.
- [x] Line C :: Right. A slice builds a new list, here with a million slots. Lines A and B only tie another name to the existing list.
- [ ] All three :: Only one of them builds a list. An assignment and a call both hand over the object itself, which is why a function can change the list of its caller.
:::

::: quiz
What does this program print?

```python
def tidy(items):
    items.sort()
    items = items[:2]
    items.append(0)
    return items

data = [5, 3, 9, 1]
result = tidy(data)
print(data, result)
```

- [ ] `[5, 3, 9, 1] [1, 3, 0]` :: The function received the list itself, not a copy. `items.sort()` sorts that list in place, and the main program sees the change through `data`.
- [x] `[1, 3, 5, 9] [1, 3, 0]` :: Yes. The sort changes the caller's list in place. The slice then builds a new list and the name `items` moves to it, so the `append` and the `return` concern the new list only.
- [ ] `[1, 3, 0] [1, 3, 0]` :: `items = items[:2]` builds a new list and moves the name `items` to it. From that line on, nothing the function does reaches the list of `data`.
- [ ] `[1, 3, 5, 9] None` :: `sort()` does return `None`, but its result is not used here. The function returns `items`, which is tied to the new list by then.
:::
