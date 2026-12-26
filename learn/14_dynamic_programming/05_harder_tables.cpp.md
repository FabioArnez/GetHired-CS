## In C++

The deletions of the trace, with both words as `const string&`.

```cpp run like=trace1
int fewest_deletions(const string& a, const string& b) {
    int n = ssize(a), m = ssize(b);
    vector<vector<int>> dp(n + 1, vector<int>(m + 1));
    for (int i = 0; i <= n; ++i) dp[i][0] = i;  // base case: nothing of b, so i letters of a go
    for (int j = 0; j <= m; ++j) dp[0][j] = j;  // base case: nothing of a, so j letters of b go
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= m; ++j) {
            if (a[i - 1] == b[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1];  // keep both letters
            } else {
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1]);  // delete one of them
            }
        }
    }
    return dp[n][m];  // the answer: both whole words
}

int main() {
    cout << fewest_deletions("tea", "seat") << "\n";
}
```

For a table over the stretches of one word, going through the rows from the bottom up is shorter than counting lengths:

```cpp part
for (int i = n - 1; i >= 0; --i)     // dp[i + 1][..] is finished: those stretches begin later
    for (int j = i + 1; j < n; ++j)  // dp[i][j - 1] is finished: that stretch ends earlier
        ...
```

Three things to know:

- `i >= 0` needs a signed `i`. With `size_t` the loop never ends.
- When you walk back through the table, append the letters to a string and turn it round once at the end with
  `ranges::reverse`. `out = letter + out` copies the whole string at every step.
- Two words of 5000 letters make a table of 25 million cells: 100 MB as `int`, 50 MB as `short`. Two rows need almost
  nothing, but then you can no longer walk back.
