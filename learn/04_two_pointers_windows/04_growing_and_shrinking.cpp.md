## In C++

The template is the same: a `for` loop moves `right`, and a `while` loop inside it moves `left`.

```cpp run like=trace1
int longest_within(const vector<int>& nums, long long budget) {
    int left = 0;
    long long total = 0;                       // the window state: the sum of nums[left..right]
    int best = 0;
    for (int right = 0; right < ssize(nums); ++right) {
        total += nums[right];                  // 1. grow
        while (total > budget) {               // 2. shrink, while the window is not valid
            total -= nums[left];
            ++left;
        }
        best = max(best, right - left + 1);    // 3. record
    }
    return best;
}

int main() {
    cout << longest_within({3, 1, 2, 4, 1, 1, 1}, 5) << "\n";
}
```

Three things to know:

- `if` instead of `while` in step 2 takes out one value only, and one large value may need many to leave. The compiler
  cannot help you there. In C++ a `left` that runs too far reads outside the vector instead of raising an error.
- For the shortest window, `int best = INT_MAX;` means "nothing found yet". Test for it before you return, and never add to
  it: `INT_MAX + 1` is undefined behaviour.
- A window over a string is two numbers. `s.substr(left, right - left + 1)` copies the window, and its second argument is
  a length, not an end. In a loop it costs O(n) per round. Cut the answer out once, at the end.
