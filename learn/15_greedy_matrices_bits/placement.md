Questions for the placement check: does the learner know that a greedy choice needs an argument, and can they
do index arithmetic on a matrix?

::: quiz
A lorry may carry 10 tonnes. Three crates weigh 6, 5 and 5 tonnes. A loader works greedily: it always takes
the heaviest crate that still fits. Which statement is right?

- [ ] The lorry leaves with 10 tonnes: taking the heaviest crate first always fills it best :: Trace the rule. After the 6, how much room is left, and which crate fits into it?
- [ ] The lorry leaves with 10 tonnes: a greedy algorithm goes back when a choice turns out badly :: Going back is the one thing a greedy algorithm never does. It keeps the 6 and has to live with it.
- [x] The lorry leaves with 6 tonnes although 5 + 5 would fit: this greedy rule is not safe here :: Right. After the 6 only 4 tonnes of room are left. A greedy rule may be trusted only when an argument shows that its choice is part of some best answer. Without one, the choices have to be compared, for example in a table over the weights.
- [ ] The lorry leaves with 6 tonnes, and only trying every set of crates could do better :: The first half is right. But a table over the possible weights finds the best load without listing every set of crates.
:::

::: predict
What does this print?

```python
m = [[1, 2, 3, 4],
     [5, 6, 7, 8],
     [9, 10, 11, 12]]
rows, cols = len(m), len(m[0])
r, c = 0, 3
print(m[rows - 1 - r][c], m[r][cols - 1 - c], [m[i][cols - 1 - i] for i in range(rows)])
```

`rows - 1 - r` is the mirror image of row 0 from top to bottom, the last row: `m[2][3]` is 12.
`cols - 1 - c` is the mirror image of column 3 from left to right, column 0: `m[0][0]` is 1. The cells
`(i, cols - 1 - i)` start in the top-right corner and go one step down and one step to the left each time:
4, 7 and 10.
:::
