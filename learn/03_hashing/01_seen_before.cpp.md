## In C++

The four parts are the same. The memory is an `unordered_set`, and "nothing found" is `nullopt`.

```cpp run like=predict1
optional<int> first_repeat(const vector<int>& nums) {
    unordered_set<int> seen;             // 1. create the memory
    for (int x : nums) {                 // 2. walk the input once
        if (seen.contains(x)) return x;  // 3. ask the memory first
        seen.insert(x);                  // 4. then remember the current value
    }
    return nullopt;
}

int main() {
    cout << show(first_repeat({4, 7, 1, 7, 4})) << "\n";
}
```

When you need a position, the memory is an `unordered_map<int, int>`. Ask it with `find`:

```cpp part
auto it = where.find(partner);
if (it != where.end()) return vector{it->second, j};  // it->first is the key, it->second the value
where[x] = j;                                         // inserts, or replaces the old position
```

Three things to know:

- `where[partner]` does not raise an error for a missing key. It **inserts** the key with the value 0, and 0 looks like
  a position. Use `contains` or `find` to ask.
- `find(nums.begin(), nums.end(), x)` on a vector is the slow search again, hidden in one call.
- The order of the keys is not defined. It is not the order in which you added them, as in Python.
