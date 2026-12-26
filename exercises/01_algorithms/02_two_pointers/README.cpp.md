```cpp
vector<int> pair_with_sum(const vector<int>& a, int target) {
    int lo = 0, hi = ssize(a) - 1;
    while (lo < hi) {
        int s = a[lo] + a[hi];
        if (s == target) return {lo, hi};
        if (s < target) ++lo;   // a[lo] is too small even with the largest partner: discard it
        else --hi;              // a[hi] is too big even with the smallest partner: discard it
    }
    return {};
}
```

```cpp
int keep_in_place(vector<int>& a, const function<bool(int)>& keep) {
    int write = 0;
    for (int read = 0; read < ssize(a); ++read)
        if (keep(a[read])) a[write++] = a[read];  // dedup a sorted array: write == 0 || a[read] != a[write - 1]
    a.resize(write);                              // or return write, the new length
    return write;
}
```
