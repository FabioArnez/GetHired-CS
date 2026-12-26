## In C++

A one-pass greedy is a plain loop with one or two numbers beside it. Nothing changes but the types.

```cpp run like=predict2
vector<int> cuts(const vector<int>& far) {
    vector<int> ends;
    int reach = 0;  // the furthest position that anything so far is tied to
    for (int i = 0; i < ssize(far); ++i) {
        reach = max(reach, far[i]);
        if (i == reach) ends.push_back(i);
    }
    return ends;
}

int main() {
    cout << show(cuts({0, 3, 2, 3, 5, 5})) << "\n";
}
```

The summary of one side works in the same way. "No such day" is an empty `optional`:

```cpp
optional<int> first_wide_day(const vector<int>& levels, int d) {
    int lowest = levels[0], highest = levels[0];
    for (int day = 0; day < ssize(levels); ++day) {
        lowest = min(lowest, levels[day]);
        highest = max(highest, levels[day]);
        if (highest - lowest >= d) return day;
    }
    return nullopt;
}
```

Three things to know:

- Start a running minimum, maximum or best sum with the first item, not with `0`: with negative numbers, 0 may beat
  every item. `INT_MIN` is no safe start for a sum either, because adding a negative number to it overflows.
- A level that goes up and down over the whole input adds up many items. Ask how large they are, and carry the sum as
  `long long` if `int` is too small.
- The carried number must be signed if it can fall below zero. An `unsigned` battery never does: it jumps to a huge
  value, and the test `battery < 0` is always false.
