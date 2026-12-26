## In C++

The loop is the same. The two pointers are positions of type `int`, and "no pair fits" is an empty `optional`.

```cpp run like=trace1
optional<int> best_pair_sum(const vector<int>& nums, int limit) {
    int lo = 0, hi = ssize(nums) - 1;  // one pointer at each end
    optional<int> best;
    while (lo < hi) {                  // a pair needs two different positions
        int s = nums[lo] + nums[hi];   // 1. look at the two ends
        if (s > limit) {
            --hi;                      // 2. nums[hi] is finished: too much with every partner left
        } else {
            if (!best || s > *best) best = s;
            ++lo;                      // 2. nums[lo] is finished: this was its largest partner
        }
    }
    return best;
}

int main() {
    cout << show(best_pair_sum({2, 3, 5, 8, 11, 14}, 12)) << "\n";
}
```

Three things to know:

- `size_t hi = nums.size() - 1` is a huge number for an empty vector, so the loop runs and reads outside it. The same
  happens when an unsigned `hi` stands at 0 and moves once more. Use `int` with `ssize(nums)`, which is signed.
- The sum of two `int` values can be larger than an `int` holds. If the values may lie above 10^9, write
  `long long s = 1LL * nums[lo] + nums[hi];`. The type of `s` alone does not help: the sum is computed first.
- The standard library compares both ends in one line: `equal(s.begin(), s.begin() + s.size() / 2, s.rbegin())` is true
  when `s` reads the same both ways. It copies nothing. An interviewer will still want to see the loop.
