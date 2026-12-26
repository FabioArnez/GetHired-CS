## In C++

The crossing of the trace. A table with rows and columns is a vector of vectors.

```cpp run like=trace1
int cheapest_crossing(const vector<vector<int>>& field) {
    int rows = ssize(field), cols = ssize(field[0]);
    vector<vector<int>> dp(rows, vector<int>(cols));  // 1. dp[r][c]: the cheapest way to (r, c)
    dp[0][0] = field[0][0];                           // 3. the start, the first row and column
    for (int c = 1; c < cols; ++c) dp[0][c] = dp[0][c - 1] + field[0][c];
    for (int r = 1; r < rows; ++r) dp[r][0] = dp[r - 1][0] + field[r][0];
    for (int r = 1; r < rows; ++r)                    // 4. row by row
        for (int c = 1; c < cols; ++c)                // 2. from above or from the left
            dp[r][c] = field[r][c] + min(dp[r - 1][c], dp[r][c - 1]);
    return dp[rows - 1][cols - 1];                    // 5. the bottom-right cell
}

int main() {
    cout << cheapest_crossing({{7, 1, 3, 9}, {5, 5, 8, 6}, {8, 1, 3, 4}}) << "\n";
}
```

When a cell reads only the row above, two rows are enough. `swap` exchanges two vectors without copying their numbers:

```cpp part
vector<int> above(cols), row(cols);
for (int r = 1; r < rows; ++r) {
    ...               // fill `row` from `above`
    swap(above, row);  // the finished row is `above` in the next round
}
```

Three things to know:

- After the `swap`, `row` still holds the numbers of two rows ago. Every cell must be written again, also the ones that
  become 0. In the table for two strings that means an `else` for letters that differ.
- `dp[r - 1][-1]` is not the last cell of the row, as in Python, and it raises no error. The extra row and column of
  zeros for two strings avoid this read.
- Rows outside, columns inside: the cells of one row lie next to each other in memory. The other way round the loop
  gives the same answer, and on a large table it is several times slower.
