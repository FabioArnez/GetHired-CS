## In C++

The program is the same line by line. The memory is an `unordered_set`, and the running total is a `long long`.

```cpp run like=run2
bool has_zero_stretch(const vector<int>& nums) {
    unordered_set<long long> seen{0};           // 1. create the memory: the total before any value
    long long total = 0;
    for (int x : nums) {                        // 2. walk the input once
        total += x;                             //    the running total after this value
        if (seen.contains(total)) return true;  // 3. ask the memory first
        seen.insert(total);                     // 4. then remember the current total
    }
    return false;
}

int main() {
    cout << show(has_zero_stretch({4, -1, 2, -1, 6})) << "\n";
    cout << show(has_zero_stretch({1, 2, 3})) << "\n";
    cout << show(has_zero_stretch({2, -2, 5})) << "\n";
}
```

The table of running totals, for many questions about sums:

```cpp
vector<long long> build_prefix(const vector<int>& nums) {
    vector<long long> prefix(nums.size() + 1);  // n + 1 entries, all 0
    for (size_t i = 0; i < nums.size(); ++i) prefix[i + 1] = prefix[i] + nums[i];
    return prefix;  // the sum of positions i to j - 1 is prefix[j] - prefix[i]
}
```

Three things to know:

- A sum needs more room than its values: 100 000 values of 10^9 add up to 10^14. The type of the total, of the table
  **and** of the keys in the set or map must be `long long`. An `unordered_set<int>` cuts a larger total off without an
  error, and then finds stretches that do not exist.
- `prefix[-1]` is not the last entry. It reads outside the vector, which is undefined behaviour. The last entry is
  `prefix.back()`.
- `partial_sum` from the standard library builds the table without the leading 0, and it adds in the type of the input
  values. With a `vector<int>` it can overflow even if the output is a `vector<long long>`.
