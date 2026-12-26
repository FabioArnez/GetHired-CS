## In C++

The loop is the same. The test is a lambda, and the middle is computed without the sum `lo + hi`.

```cpp run like=predict2
int first_true(int n, const function<bool(int)>& ok) {
    int lo = 0, hi = n;                // 2. set the range; n means "no position passes"
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;  // 3. look at the middle
        if (ok(mid)) {                 // 1. the test
            hi = mid;                  // 4. mid passes: keep it, drop everything to its right
        } else {
            lo = mid + 1;              // 4. mid fails: drop it and everything to its left
        }
    }
    return lo;                         // 5. the first position that passes, or n
}

int main() {
    vector<int> nums = {4, 8, 15, 16, 23, 42};
    int n = nums.size();
    cout << first_true(n, [&](int i) { return nums[i] >= 16; }) << "\n";
    cout << first_true(n, [&](int i) { return nums[i] >= 100; }) << "\n";
    cout << first_true(n, [&](int i) { return nums[i] >= 0; }) << "\n";
}
```

The two functions of `bisect` are `lower_bound` and `upper_bound`. They return iterators, not positions:

```cpp
int how_many(const vector<int>& nums, int x) {
    auto first = lower_bound(nums.begin(), nums.end(), x);  // bisect_left: the first value >= x
    auto after = upper_bound(nums.begin(), nums.end(), x);  // bisect_right: the first value > x
    return after - first;                                   // first - nums.begin() is a position
}
```

Four things to know:

- `(lo + hi) / 2` is wrong for very large ranges: `lo + hi` can overflow an `int`. Interviewers listen for
  `lo + (hi - lo) / 2`. C++20 also has `midpoint(lo, hi)`.
- "No position passes" is `nums.end()` in the library. Compare with it before you write `*it`: reading the end is
  undefined behaviour, not an exception. `nums[-1]` is undefined behaviour too, and never the last element.
- `partition_point(nums.begin(), nums.end(), test)` is the general template, but it wants the answers the other way
  round: yes first, then no. It returns the first position that says **no**.
- `binary_search(nums.begin(), nums.end(), x)` returns only `true` or `false`. It does not tell you where `x` is.
