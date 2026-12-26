## In C++

Two positions, one in each vector. The rule that decides who leaves is the same comparison.

```cpp run like=trace1
int closest_across(const vector<int>& a, const vector<int>& b) {
    int i = 0, j = 0;                         // one pointer in each vector
    int best = abs(a[0] - b[0]);
    while (i < ssize(a) && j < ssize(b)) {
        best = min(best, abs(a[i] - b[j]));   // 1. look at the current pair
        if (a[i] < b[j]) ++i;  // 2. a[i] leaves: no b still to come is closer to it than b[j]
        else ++j;              // 2. b[j] leaves: no a still to come is closer to it than a[i]
    }
    return best;
}

int main() {
    cout << closest_across({2, 9, 14}, {5, 6, 13, 21}) << "\n";
}
```

For "fix one, then two pointers on the rest", sort first and skip a fixed value that was there in the round before:

```cpp part
sort(nums.begin(), nums.end());
for (int i = 0; i + 2 < ssize(nums); ++i) {
    if (i > 0 && nums[i] == nums[i - 1]) continue;  // the same fixed value: the same answers
    int lo = i + 1, hi = ssize(nums) - 1;           // two pointers on the rest
```

Three things to know:

- `sort` changes the vector itself. If the parameter is a `vector<int>&`, the caller's data is reordered. Take the
  parameter by value, or sort a copy, and say which one you chose.
- Write `i + 2 < ssize(nums)` and not `i < nums.size() - 2`: with fewer than two elements the unsigned subtraction wraps
  around, and the loop reads outside the vector.
- Test the bounds before you read: `while (lo < hi && nums[lo] == nums[lo - 1])`. `&&` stops at the first false part. In
  the other order the last round reads a place that does not exist.
