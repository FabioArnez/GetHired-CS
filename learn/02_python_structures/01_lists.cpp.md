## In C++

Python's list is a `vector` in C++: one block of numbered slots with spare room at the end. The costs are the same. What
differs is `=`: it copies the whole vector, where Python only gives the list a second name.

```cpp run like=predict1
int main() {
    vector<int> a{1, 2, 3};
    vector<int>& b = a;  // a reference: a second name for the same vector
    vector<int> c = a;   // a copy with its own block: O(n)
    a.push_back(4);
    b[0] = 9;
    cout << show(a) << " " << show(b) << " " << show(c) << "\n";
}
```

| Python | C++ | cost |
|---|---|---|
| `nums.append(x)` | `v.push_back(x)` | O(1), amortised |
| `x = nums.pop()` | `x = v.back(); v.pop_back();` | O(1) |
| `nums.insert(0, x)`, `nums.pop(0)` | `v.insert(v.begin(), x)`, `v.erase(v.begin())` | O(n) |
| `x in nums` | `find(v.begin(), v.end(), x) != v.end()` | O(n) |
| `nums[a:b]` | `vector<int>(v.begin() + a, v.begin() + b)` | O(b - a) |

To remove every value that passes a test, do not call `erase` in a loop. One call does it in one pass:

```cpp
vector<int> nums{1, 2, 2, 3};
erase_if(nums, [](int x) { return x == 2; });  // C++20, O(n) for all of them together
```

Three things to know:

- `v[i]` does not check the index. `v[-1]` is not the last element but undefined behaviour. The last element is
  `v.back()`, and `v.at(i)` checks and throws `out_of_range`.
- When the block is full, `push_back` moves all elements to a new one. Every reference, pointer and iterator into the
  vector is invalid from then on. Keep an index instead, or `reserve` enough room first.
- All elements have the same type and stand next to each other in memory. A Python list holds references to objects that
  lie elsewhere. That is why the same O(n) loop is much faster over a `vector<int>`.
