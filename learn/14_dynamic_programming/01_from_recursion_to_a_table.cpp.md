## In C++

The table is a `vector<int>`. The five questions are answered in the same places.

```cpp run like=trace3
int cheapest_crossing(const vector<int>& heights) {
    int n = ssize(heights);
    vector<int> dp(n);                                // 1. dp[i]: cheapest cost to stone i
    if (n > 1) dp[1] = abs(heights[1] - heights[0]);  // 3. it starts with dp[0] = 0 and dp[1]
    for (int i = 2; i < n; ++i) {                     // 4. the order: left to right
        int step = dp[i - 1] + abs(heights[i] - heights[i - 1]);  // 2. it needs two cells before it
        int leap = dp[i - 2] + abs(heights[i] - heights[i - 2]);
        dp[i] = min(step, leap);
    }
    return dp[n - 1];                                 // 5. the answer: the last cell
}

int main() {
    cout << cheapest_crossing({5, 1, 4, 9, 3, 7, 6}) << "\n";
}
```

There is no `@cache`. For the recursion with a memory you keep the memory yourself, and -1 says "not known yet":

```cpp
vector<int> heights = {4, 7, 2, 6, 8};
vector<int> memo(heights.size(), -1);
function<int(int)> cheapest = [&](int i) {
    if (i == 0) return 0;
    if (memo[i] != -1) return memo[i];
    int best = cheapest(i - 1) + abs(heights[i] - heights[i - 1]);
    if (i >= 2) best = min(best, cheapest(i - 2) + abs(heights[i] - heights[i - 2]));
    return memo[i] = best;
};
```

Three things to know:

- If the recursion is a function of its own, pass the memory as `vector<int>& memo`. Without the `&`, every call writes
  into a copy, nothing is remembered, and the search is exponential again. The answers stay right, so no small test
  shows it.
- For n = 1 there is no `dp[1]`. Writing to it anyway raises no error and damages other memory.
- Tables that count ways grow fast. `int` ends at about 2.1 * 10^9, `long long` at about 9.2 * 10^18. Name the type
  before you write the table.
