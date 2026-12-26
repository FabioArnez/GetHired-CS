```cpp
int index_of(const vector<int>& nums, int target) {
    int lo = 0, hi = ssize(nums) - 1;    // invariant: if target is present, it is in nums[lo..hi]
    while (lo <= hi) {                   // [lo, hi] non-empty
        int mid = lo + (hi - lo) / 2;    // lo + hi could overflow
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) lo = mid + 1;  // mid is excluded on both sides...
        else hi = mid - 1;                     // ...so the range always shrinks
    }
    return -1;                           // (lo is now the insertion point)
}
```

```cpp
// Smallest x in [lo, hi) with pred(x) true, or hi if there is none.
// Requires pred to be false...false true...true on [lo, hi).
int first_true(int lo, int hi, const function<bool(int)>& pred) {
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (pred(mid)) hi = mid;         // mid may be the answer: keep it
        else lo = mid + 1;               // mid is false: the answer is to its right
    }
    return lo;
}
```
