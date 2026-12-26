## In C++

Nothing changes in the four steps. What needs care is the right end of the range, because `size()` is unsigned.

```cpp run like=predict1
int peak_position(const vector<int>& nums) {
    int lo = 0, hi = ssize(nums) - 1;     // 1. the peak is one of the positions lo to hi
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] > nums[mid + 1]) {  // 2. the question at mid: is the list falling here?
            hi = mid;                     // 3. yes: the peak is mid or to its left
        } else {
            lo = mid + 1;                 // 3. no, still rising: the peak is to the right of mid
        }
    }
    return lo;                            // 4. mid < hi in every round, so mid + 1 exists
}

int main() {
    cout << peak_position({3, 5, 9, 6, 2, 1}) << " " << peak_position({1, 2, 5, 9}) << " "
         << peak_position({9, 5, 2}) << "\n";
}
```

Three things to know:

- Step 4 of the recipe matters more here than in Python. If `mid + 1` is one past the end, `nums[mid + 1]` does not
  raise an error. It is undefined behaviour: the program may read some number and return a wrong position. Say aloud
  why the index exists: `mid < hi`, and `hi` is a valid position.
- Keep `lo`, `hi` and `mid` signed. With `size_t hi = nums.size() - 1`, an empty vector gives a huge `hi`, and a loop
  that writes `hi = mid - 1` jumps to the same huge number when `mid` is 0.
- `lower_bound` and `partition_point` hand your test one **value**, not its position. A question that also looks at a
  neighbour needs your own loop, and that is why interviewers like these problems.
