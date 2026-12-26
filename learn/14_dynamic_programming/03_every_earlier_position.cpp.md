## In C++

The tower of the trace. Each cell looks back at all earlier cells, and the answer is the largest cell.

```cpp run like=trace1
int tallest_tower(const vector<int>& weights, const vector<int>& heights) {
    int n = ssize(weights);
    vector<int> best(n);                 // 1. best[i]: the tallest tower with box i on top
    for (int i = 0; i < n; ++i) {        // 4. left to right
        best[i] = heights[i];            // 3. box i on the floor
        for (int j = 0; j < i; ++j)      // 2. every earlier box j that may carry box i
            if (weights[j] > weights[i]) best[i] = max(best[i], best[j] + heights[i]);
    }
    return ranges::max(best);            // 5. the largest cell
}

int main() {
    cout << tallest_tower({5, 8, 3, 6, 4}, {2, 3, 4, 2, 1}) << "\n";
}
```

For the second shape, splitting a row, the cells start at "no way found yet". An `int` has no infinity, so you choose
one:

```cpp
const int INF = 1'000'000'000;  // larger than every real cost, and INF + INF still fits in an int
int n = 4;
vector<int> cost(n + 1, INF);
cost[0] = 0;
```

Three things to know:

- `INT_MAX` in place of `INF` is safe only as long as nothing is added to a cell that is still unknown: `INT_MAX + 1` is
  an overflow, and the result is usually a very small number, which then wins every `min`.
- `ranges::max(best)` needs at least one element. For an empty input, return before you call it.
- `ranges::max` gives the value. For the position, to walk back through `prev`, use `ranges::max_element(best)`: it
  returns an iterator, and `it - best.begin()` is the index.
