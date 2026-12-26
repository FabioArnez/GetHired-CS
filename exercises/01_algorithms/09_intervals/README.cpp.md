```cpp
vector<vector<int>> merge_intervals(vector<vector<int>> intervals) {  // by value: sorting leaves the caller's alone
    sort(intervals.begin(), intervals.end());                 // vectors compare like tuples: by start, then end
    vector<vector<int>> out;
    for (const auto& iv : intervals) {
        if (!out.empty() && iv[0] <= out.back()[1])           // overlaps the last merged interval
            out.back()[1] = max(out.back()[1], iv[1]);        // max: a nested interval must not shrink it
        else
            out.push_back(iv);
    }
    return out;
}
```

```cpp part
int i = 0;
while (i < n && intervals[i][1] < new_start) ++i;  // 1) entirely before: copy
while (i < n && intervals[i][0] <= new_end) ++i;   // 2) overlapping: widen new_start / new_end
// append the widened interval, then 3) copy the rest
```

```cpp
vector<vector<int>> intersections(const vector<vector<int>>& A, const vector<vector<int>>& B) {
    vector<vector<int>> out;
    size_t i = 0, j = 0;
    while (i < A.size() && j < B.size()) {
        int lo = max(A[i][0], B[j][0]), hi = min(A[i][1], B[j][1]);
        if (lo <= hi) out.push_back({lo, hi});
        if (A[i][1] < B[j][1]) ++i;    // advance the one that ENDS first: it has no partners left
        else ++j;
    }
    return out;
}
```

```cpp
int rooms_needed(vector<vector<int>> intervals) {
    sort(intervals.begin(), intervals.end());
    priority_queue<int, vector<int>, greater<>> ends;  // end times of the rooms in use
    for (const auto& iv : intervals) {
        if (!ends.empty() && ends.top() <= iv[0]) ends.pop();  // the room that frees first is free by now
        ends.push(iv[1]);
    }
    return ends.size();
}
```
