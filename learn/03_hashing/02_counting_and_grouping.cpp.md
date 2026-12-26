## In C++

The memory that holds a number per value is an `unordered_map<int, int>`. `counts[x]` creates a missing key with the
value 0, so counting needs no counterpart of `get(x, 0)`.

```cpp run like=predict1
pair<int, int> most_common(const vector<int>& nums) {
    unordered_map<int, int> counts;
    for (int x : nums) ++counts[x];     // one pass to count
    int best = 0, best_count = 0;
    for (auto [x, count] : counts) {    // one pass over the counts
        if (count > best_count) {
            best = x;
            best_count = count;
        }
    }
    return {best, best_count};
}

int main() {
    cout << show(most_common({5, 2, 5, 9, 2, 5})) << "\n";
}
```

For groups, the value is a vector. `groups[key]` creates an empty one the first time a key is used:

```cpp
unordered_map<int, vector<string>> by_length(const vector<string>& words) {
    unordered_map<int, vector<string>> groups;  // length -> the words of that length
    for (const string& w : words) groups[w.size()].push_back(w);
    return groups;
}
```

Three things to know:

- `if (counts[x] == 0)` changes the map: it inserts `x`. The map then has more keys than there are different values,
  and `counts.size()` is wrong. To ask without changing anything, use `contains` or `find`.
- `unordered_map` has no hash function for a `pair`, a `tuple` or a `vector`. With such a key, take a `map` (O(log n)
  per step, it only needs `<`), or make a `string` or one number out of the key. An `array<int, 26>` works as the key
  of a `map` too.
- Two maps can be compared with `==`, which costs O(n). When two values share the highest count, the winner depends on
  the order of the map, and that order is not defined.
