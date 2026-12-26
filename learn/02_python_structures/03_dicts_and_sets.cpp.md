## In C++

There are two of each. `unordered_map` and `unordered_set` are hash tables, like `dict` and `set`: O(1) on average.
`map` and `set` are balanced search trees: O(log n), and always in order of the keys. The operations on two sets work
on sorted ranges, so they go well with `set`:

```cpp run like=predict4
int main() {
    set<int> a{1, 2, 3, 4}, b{3, 4, 5};
    vector<int> either, both, only_a;
    set_union(a.begin(), a.end(), b.begin(), b.end(), back_inserter(either));
    set_intersection(a.begin(), a.end(), b.begin(), b.end(), back_inserter(both));
    set_difference(a.begin(), a.end(), b.begin(), b.end(), back_inserter(only_a));
    cout << show(either) << " " << show(both) << " " << show(only_a) << "\n";

    vector<int> nums{5, 3, 5, 1, 3};
    set<int> distinct(nums.begin(), nums.end());
    distinct.insert(1);  // already there: nothing happens
    distinct.erase(9);   // not there: nothing happens
    cout << distinct.size() << " " << show(vector<int>(distinct.begin(), distinct.end())) << "\n";
}
```

| Python | C++ |
|---|---|
| `key in d` | `d.contains(key)` (C++20) |
| `d[key] = v` | `d[key] = v` |
| `d[key]`, `KeyError` if missing | `d.at(key)`, throws `out_of_range` if missing |
| `d.get(key, 0)` | `auto it = d.find(key);`, then `it == d.end() ? 0 : it->second` |
| `del d[key]` | `d.erase(key)`, which returns 0 or 1 and never fails |

Three things to know:

- `d[key]` **inserts** a missing key, with the value 0 or an empty value. That is handy for counting (`++d[key]`) and
  wrong for asking. For the same reason it does not compile on a `const` map.
- A `dict` remembers the order in which the keys came. `unordered_map` has no order that you can rely on, and `map` has
  the order of the keys.
- `unordered_set<pair<int, int>>` does not compile: the library has no hash for a pair. Use `set<pair<int, int>>`, or
  make one number of the two, such as `row * columns + column`.
