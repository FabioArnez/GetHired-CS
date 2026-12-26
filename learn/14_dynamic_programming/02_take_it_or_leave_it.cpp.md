## In C++

The table is a vector of rows. Row 0 is all zeros, which `vector<int>(cap + 1)` already gives.

```cpp run like=trace1
int best_value(const vector<int>& weights, const vector<int>& values, int cap) {
    int n = ssize(weights);
    vector<vector<int>> dp(n + 1, vector<int>(cap + 1));  // 1. dp[i][c]; 3. row 0 is all zeros
    for (int i = 1; i <= n; ++i) {                        // 4. the order: row by row
        int w = weights[i - 1], v = values[i - 1];
        for (int c = 0; c <= cap; ++c) {
            dp[i][c] = dp[i - 1][c];                                    // 2. leave it ...
            if (w <= c) dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v);  //    ... or take it
        }
    }
    return dp[n][cap];  // 5. the answer: bottom right
}

int main() {
    cout << best_value({1, 4, 5, 2}, {3, 7, 9, 8}, 6) << "\n";
}
```

With one row, the direction of the inner loop decides how often an item may be used:

```cpp part
for (int c = cap; c >= w; --c) dp[c] = max(dp[c], dp[c - w] + v);   // each item at most once
for (int c = w; c <= cap; ++c) dp[c] = max(dp[c], dp[c - w] + v);   // each item any number of times
```

Three things to know:

- Keep `c`, `w` and `cap` as `int`. A loop down with a `size_t` never becomes negative: `c >= 0` is always true.
- The full table needs (n + 1) * (cap + 1) numbers of 4 bytes. For 1000 items and a capacity of 100,000 that is 400 MB,
  and one row is 0.4 MB. Say this when you go from the table to the row.
- When the cells count ways and do not hold a best value, an `int` is soon too small. Use `long long` for the row and
  for the return type. Many problems ask for the count modulo 1,000,000,007 instead.
