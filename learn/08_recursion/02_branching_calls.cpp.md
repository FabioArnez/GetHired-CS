## In C++

The tree of calls is the same. Look at the parameters: the vector goes down as a reference, and only the positions
change.

```cpp run like=trace1
int largest(const vector<int>& nums, int lo, int hi) {
    if (lo == hi) return nums[lo];            // base case: a range of one value
    int mid = lo + (hi - lo) / 2;
    int left = largest(nums, lo, mid);        // smaller call 1: the left half
    int right = largest(nums, mid + 1, hi);   // smaller call 2: the right half
    return max(left, right);                  // one step: the larger of the two answers
}

int main() {
    cout << largest({3, 5, 8, 9, 1}, 0, 4) << "\n";
}
```

When the same call comes again and again, hand a memory down as well. This time it is a reference **without** `const`,
because every call writes into the same map:

```cpp
long long seq(int n, unordered_map<int, long long>& known) {
    if (n < 2) return 1;
    if (auto it = known.find(n); it != known.end()) return it->second;
    return known[n] = seq(n - 1, known) + 2 * seq(n - 2, known);
}
```

Four things to know:

- If you forget the `&` at `known`, every call gets a copy of the map, and what it writes is lost. The answers are
  right, and the running time is exponential again.
- `if (known[n]) return known[n];` is a trap: `known[n]` inserts a 0 for a missing key, and a true answer of 0 looks
  like "not known yet". Use `find` or `contains`.
- When the keys are 0 to n, a `vector<long long> known(n + 1, -1)` does the same without hashing and is much faster.
- A lambda cannot call itself by name. Interview code often writes `function<void(int)> visit = [&](int i) { ... };`.
  It works, but every call goes through an extra jump. A plain function with one more parameter is faster and easier
  to read.
