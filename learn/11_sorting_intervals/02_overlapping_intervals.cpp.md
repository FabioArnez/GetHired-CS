## In C++

The sweep is the same: sort by start, then carry the start of the group and its furthest end.

```cpp run like=trace1
int time_in_use(const vector<vector<int>>& bookings) {
    auto xs = bookings;  // a copy, so that the caller's list stays as it is
    sort(xs.begin(), xs.end());
    int first = xs[0][0], far = xs[0][1];
    int total = 0;
    for (size_t i = 1; i < xs.size(); ++i) {
        int start = xs[i][0], end = xs[i][1];
        if (start > far) {  // a gap: the group is finished
            total += far - first;
            first = start;
            far = end;
        } else {
            far = max(far, end);
        }
    }
    return total + (far - first);  // the last group
}

int main() {
    cout << time_in_use({{6, 9}, {1, 3}, {12, 14}, {2, 7}, {4, 5}, {14, 17}}) << "\n";
}
```

Vectors, pairs and tuples are compared item by item, so the plain `sort` orders by start and then by end. For another
order you pass a function that answers "does `a` come before `b`?":

```cpp
vector<vector<int>> xs = {{1, 9}, {3, 4}, {6, 7}};
sort(xs.begin(), xs.end(), [](const auto& a, const auto& b) { return a[1] < b[1]; });  // by end
```

Three things to know:

- The function returns a `bool`. `return a[1] - b[1];`, the habit from Java, compiles, because any number except 0
  counts as true. The order is then nonsense, and `sort` may read outside the vector.
- `for (auto [start, end] : xs)` takes a `pair` or an `array` apart, but not a `vector`: its length is not known to
  the compiler. Read `x[0]` and `x[1]`, or store the intervals as pairs.
- `xs[0]` of an empty vector is undefined behaviour. The function above needs a line for the empty list as soon as the
  statement allows one.
