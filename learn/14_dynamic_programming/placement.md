Questions for the placement check: can the learner already fill a table from a recurrence, and read the
"leave it or take it" cell of a table over amounts?

::: predict
`dp[i]` is the smallest total of tolls paid on a trip that starts at gate 0 and ends at gate `i`, when a move
goes on to the next gate or passes over one. What does this program print?

```python
tolls = [2, 7, 1, 8, 3, 4]
dp = [0] * 6
dp[0] = tolls[0]
dp[1] = dp[0] + tolls[1]
for i in range(2, 6):
    dp[i] = tolls[i] + min(dp[i - 1], dp[i - 2])
print(dp)
```

Every cell adds its own toll to the smaller of the two cells before it: 1 + 2 = 3, then 8 + 3 = 11, then
3 + 3 = 6, then 4 + 6 = 10. A cell is the answer to its own smaller question, the cheapest trip that ends at
that gate, and it is final once it is written.
:::

::: quiz
A rucksack table has one row for each item and one column for each capacity: `dp[i][c]` is the best total
value that the first `i` items can reach in a rucksack of capacity `c`, with every item packed at most once.
Item `i` weighs `w`, is worth `v`, and `w <= c`. Which expression fills `dp[i][c]`?

- [ ] `dp[i - 1][c] + v` :: This adds the value of item `i` without giving up any room for it. Taking the item uses up `w` of the capacity, so the rest must fit into `c - w`.
- [ ] `max(dp[i - 1][c], dp[i][c - w] + v)` :: Look at the row of the second cell. `dp[i][c - w]` belongs to the row of item `i` itself, so it may already contain item `i`, and the item would be packed twice.
- [x] `max(dp[i - 1][c], dp[i - 1][c - w] + v)` :: Leave the item: the row above, same capacity. Take it: its value plus what the earlier items reach in the room that is left.
- [ ] `max(dp[i - 1][c], dp[i - 1][c - 1] + v)` :: Taking the item gives up `w` units of capacity, not one. The cell to read is `w` columns to the left.
:::
