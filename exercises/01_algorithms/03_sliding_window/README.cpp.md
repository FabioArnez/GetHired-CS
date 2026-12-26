```cpp part
int left = 0, best = 0;
State state;                          // counts, a set or a sum that describes s[left..right]
for (int right = 0; right < ssize(s); ++right) {
    state.add(s[right]);
    while (!state.valid()) state.remove(s[left++]);  // shrink until valid again
    best = max(best, right - left + 1);
}
```

```cpp part
int left = 0, best = INT_MAX;         // INT_MAX at the end: no window was valid
for (int right = 0; right < ssize(s); ++right) {
    state.add(s[right]);
    while (state.valid()) {
        best = min(best, right - left + 1);  // record BEFORE removing s[left]
        state.remove(s[left++]);
    }
}
```

```cpp
vector<int> window_maxima(const vector<int>& nums, int k) {
    vector<int> out;
    deque<int> dq;                    // indices; values decreasing from front to back
    for (int i = 0; i < ssize(nums); ++i) {
        while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();  // dominated: can never be a maximum again
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();  // the front slid out of the window
        if (i >= k - 1) out.push_back(nums[dq.front()]);
    }
    return out;
}
```
