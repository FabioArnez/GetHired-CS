## In C++

The idea does not change: write the count first, then the items. The reader copies a range out of the vector, given by
two iterators.

```cpp run like=trace1
int main() {
    vector<int> flat{2, 0, 3, 0, 3, 2, 2, 1};
    vector<vector<int>> groups;
    int i = 0;
    while (i < ssize(flat)) {
        int count = flat[i];
        int start = i + 1;
        int end = start + count;
        groups.push_back(vector<int>(flat.begin() + start, flat.begin() + end));
        i = end;
    }
    cout << show(groups) << "\n";
}
```

For the writer, `insert` appends a whole range, as `extend` does:

```cpp
vector<int> flat, group{0, 3};
flat.push_back(ssize(group));
flat.insert(flat.end(), group.begin(), group.end());
```

Three things to know:

- A Python slice that goes past the end is just shorter. In C++ `flat.begin() + end` past the end is undefined
  behaviour, so one wrong count reads memory that is not yours. If the data comes from a file or a network, check
  `0 <= count && count <= ssize(flat) - start` before you use it. Many real security holes are this missing check.
- `size()` is unsigned. `flat.size() - start` never becomes negative: it wraps round to a huge number, and the check
  passes. Compare signed numbers, with `ssize`.
- Separators fail here for the same reason as in Python, and there is no `split` and no `join`.
  `getline(stream, piece, ',')` reads up to the next comma. It gives nothing at all for an empty text, where Python's
  `split(",")` gives one empty piece.
