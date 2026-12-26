## In C++

`sort` works in place on a range, in O(n log n). The two functions of `bisect` are `lower_bound` (the first place whose
value is not less than x) and `upper_bound` (the first place whose value is greater than x). They return an iterator.
Subtract `begin()` to get an index.

```cpp run like=predict4
int main() {
    vector<int> nums{10, 20, 20, 20, 30};
    auto left = [&](int x) { return lower_bound(nums.begin(), nums.end(), x) - nums.begin(); };
    auto right = [&](int x) { return upper_bound(nums.begin(), nums.end(), x) - nums.begin(); };
    cout << left(20) << " " << right(20) << "\n";
    cout << left(25) << " " << right(25) << "\n";
    cout << left(5) << " " << right(99) << "\n";
}
```

There is no `key=`. You pass a comparator that says whether a comes before b:

```cpp
vector<string> words{"pear", "nut", "kiwi", "fig"};
sort(words.begin(), words.end(), [](const string& a, const string& b) {
    if (a.size() != b.size()) return a.size() > b.size();  // longer words first
    return a < b;                                          // then in alphabetical order
});
```

Three things to know:

- `sort` is **not** stable: equal items may change places. Python's `sorted` never does that. When their order matters,
  use `stable_sort`, or compare one more field.
- A comparator must return `false` for two equal items. With `<=` instead of `<` the behaviour is undefined, and the
  program may read outside the vector.
- `lower_bound` never says "not found". Check `it != nums.end() && *it == x`. On a `set` or a `map` call the member
  function `s.lower_bound(x)`: the free function has to walk there step by step, O(n).
