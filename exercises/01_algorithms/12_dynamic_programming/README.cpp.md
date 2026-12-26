```cpp
int min_path_sum(const vector<vector<int>>& grid) {
    auto best = [&](auto& self, int r, int c) -> int {
        if (r == 0 && c == 0) return grid[0][0];
        int least = INT_MAX;
        if (r > 0) least = min(least, self(self, r - 1, c));  // came from above
        if (c > 0) least = min(least, self(self, r, c - 1));  // came from the left
        return grid[r][c] + least;
    };
    return best(best, grid.size() - 1, grid[0].size() - 1);
}
```

```cpp
int min_path_sum(const vector<vector<int>>& grid) {
    vector<vector<int>> memo(grid.size(), vector<int>(grid[0].size(), -1));  // -1: not computed yet
    auto best = [&](auto& self, int r, int c) -> int {
        if (memo[r][c] != -1) return memo[r][c];  // each (r, c) is computed once, then looked up
        if (r == 0 && c == 0) return memo[r][c] = grid[0][0];
        int least = INT_MAX;
        if (r > 0) least = min(least, self(self, r - 1, c));
        if (c > 0) least = min(least, self(self, r, c - 1));
        return memo[r][c] = grid[r][c] + least;
    };
    return best(best, grid.size() - 1, grid[0].size() - 1);
}
```

```cpp
int min_path_sum(const vector<vector<int>>& grid) {
    int R = grid.size(), C = grid[0].size();
    vector<vector<int>> best(R, vector<int>(C));   // R independent rows
    for (int r = 0; r < R; ++r)
        for (int c = 0; c < C; ++c) {
            if (r == 0 && c == 0) best[r][c] = grid[0][0];
            else if (r == 0) best[r][c] = grid[r][c] + best[r][c - 1];  // first row: only from the left
            else if (c == 0) best[r][c] = grid[r][c] + best[r - 1][c];  // first column: only from above
            else best[r][c] = grid[r][c] + min(best[r - 1][c], best[r][c - 1]);
        }
    return best[R - 1][C - 1];
}
```

```cpp
int min_path_sum(const vector<vector<int>>& grid) {
    const int INF = 1e9;                   // not INT_MAX: INF + grid[r][c] must not overflow
    vector<int> row(grid[0].size(), INF);  // "row -1" does not exist: infinitely expensive...
    row[0] = 0;                            // ...except the entry that lets best(0, 0) = grid[0][0]
    for (const auto& costs : grid)
        for (size_t c = 0; c < row.size(); ++c) {
            int above = row[c];            // still the previous row's value
            int left = c > 0 ? row[c - 1] : INF;
            row[c] = costs[c] + min(above, left);
        }
    return row.back();
}
```

```cpp
vector<bool> sums_once(const vector<int>& items, int target) {
    vector<bool> reach(target + 1);
    reach[0] = true;
    for (int x : items)
        for (int s = target; s >= x; --s)  // DOWNWARD: reach[s - x] is still the old value -> each item once (alg75)
            reach[s] = reach[s] || reach[s - x];
    return reach;
}


vector<bool> sums_with_reuse(const vector<int>& items, int target) {
    vector<bool> reach(target + 1);
    reach[0] = true;
    for (int x : items)
        for (int s = x; s <= target; ++s)  // UPWARD: reach[s - x] may already include x -> unlimited reuse (alg69)
            reach[s] = reach[s] || reach[s - x];
    return reach;
}
```

```cpp
long long count_multisets(const vector<int>& coins, int amount) {
    vector<long long> ways(amount + 1);
    ways[0] = 1;
    for (int c : coins)                    // coins OUTSIDE: each multiset counted once -> 2
        for (int a = c; a <= amount; ++a) ways[a] += ways[a - c];
    return ways[amount];
}


long long count_orders(const vector<int>& coins, int amount) {
    vector<long long> ways(amount + 1);
    ways[0] = 1;
    for (int a = 1; a <= amount; ++a)      // amounts OUTSIDE: every order counted -> 3 (like alg67)
        for (int c : coins)
            if (c <= a) ways[a] += ways[a - c];
    return ways[amount];
}
```

```cpp part
int solve(const Data& data) {
    vector<vector<int>> memo(N, vector<int>(M, -1));      // -1 (or an optional<int>): not computed yet
    auto f = [&](auto& self, int i, int j) -> int {       // the state is the arguments
        if (BASE_CASE) return BASE_VALUE;
        int& known = memo[i][j];                          // a reference: filling it fills the table
        if (known != -1) return known;
        return known = COMBINE(self(self, SMALLER_1), self(self, SMALLER_2));  // min / max / sum / any
    };
    return f(f, START_I, START_J);
}
```

```cpp part
int n = a.size(), m = b.size();
vector<vector<int>> dp(n + 1, vector<int>(m + 1));
for (int i = 0; i <= n; ++i) dp[i][0] = BASE_ROW(i);
for (int j = 0; j <= m; ++j) dp[0][j] = BASE_COL(j);
for (int i = 1; i <= n; ++i)
    for (int j = 1; j <= m; ++j)
        // the current elements are a[i - 1] and b[j - 1]: the table is shifted by one
        dp[i][j] = TRANSITION(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]);
return dp[n][m];
```

```cpp part
vector<int> prev(m + 1), cur(m + 1);
for (int j = 0; j <= m; ++j) prev[j] = BASE_ROW_0(j);
for (int i = 1; i <= n; ++i) {
    cur[0] = BASE_COL(i);
    for (int j = 1; j <= m; ++j) cur[j] = TRANSITION(prev[j - 1], prev[j], cur[j - 1]);
    swap(prev, cur);                       // O(1), no new memory; cur is overwritten in the next round
}
return prev[m];
```
