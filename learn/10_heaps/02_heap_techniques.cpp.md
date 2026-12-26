## In C++

The second technique, the next of many, with a `priority_queue` of tuples. `greater<>` puts the earliest minute on
top:

```cpp run like=run2
vector<pair<int, int>> next_departures(const vector<vector<int>>& timetables, int n) {
    using Front = tuple<int, int, int>;                         // (minute, line, position)
    priority_queue<Front, vector<Front>, greater<>> heap;
    for (int line = 0; line < ssize(timetables); ++line)
        if (!timetables[line].empty()) heap.push({timetables[line][0], line, 0});  // 1. every front
    vector<pair<int, int>> out;
    while (!heap.empty() && ssize(out) < n) {
        auto [minute, line, pos] = heap.top();                  // 2. hand over the smallest front
        heap.pop();
        out.push_back({minute, line});
        if (pos + 1 < ssize(timetables[line]))                  // 3. the next item of that line
            heap.push({timetables[line][pos + 1], line, pos + 1});
    }
    return out;
}

int main() {
    string sep = "[";
    for (auto [minute, line] : next_departures({{4, 9, 15}, {2, 11}, {6, 7, 8}}, 5)) {
        cout << sep << "(" << minute << ", " << line << ")";
        sep = ", ";
    }
    cout << "]\n";
}
```

For an order that a tuple cannot express, write the comparison as a lambda. `true` means that a comes out **after** b:

```cpp
struct Job { int priority; string name; };
auto later = [](const Job& a, const Job& b) { return a.priority > b.priority; };  // smallest first
priority_queue<Job, vector<Job>, decltype(later)> jobs(later);
```

Four things to know:

- For the k **best** (largest) you need the worst of them on top, a min-heap with `greater<>`. For the k **smallest**
  the default max-heap is the right one, and nothing has to be negated.
- There is no `heapreplace`. Call `pop()` and then `push(x)`: twice the work, the same O(log k).
- Copy the top with `auto [a, b] = heap.top()`. With `auto&` the names refer to an item that `pop()` removes.
- Without a stream, `nth_element` finds the k best in O(n) on average, and `partial_sort` also sorts them.
