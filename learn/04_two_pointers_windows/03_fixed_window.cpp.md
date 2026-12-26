## In C++

The three steps are the same. `accumulate` adds up the first window, and iterators take the place of the slice.

```cpp run like=trace1
long long best_window_sum(const vector<int>& nums, int k) {
    // 1. build the first window
    long long total = accumulate(nums.begin(), nums.begin() + k, 0LL);
    long long best = total;                   // 3. record
    for (int i = k; i < ssize(nums); ++i) {   // 2. slide: position i enters
        total += nums[i];                     //    add the entering item
        total -= nums[i - k];                 //    take off the leaving item
        best = max(best, total);              // 3. record
    }
    return best;
}

int main() {
    cout << best_window_sum({3, 5, 1, 6, 2, 7}, 3) << "\n";
}
```

When the window state is a map of counts, a count that reaches 0 has to go:

```cpp part
if (--counts[leaving] == 0) counts.erase(leaving);  // counts.size() = different values
```

Three things to know:

- `nums.begin() + k` with `k` larger than the vector is undefined behaviour. A Python slice would just be shorter. If the
  problem does not promise `k <= n`, test it first.
- `accumulate(.., 0)` adds in `int`, because the type of the last argument decides. For a `long long` total write `0LL`.
- `vector<int>(nums.begin() + i, nums.begin() + i + k)` copies k values, and a `span` over the same place copies nothing.
  But reading all of it in every round is O(n * k) in both cases. The update is what saves the time.
