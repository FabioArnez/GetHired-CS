## In C++

An event is a `pair`. Pairs are compared like Python's tuples, by `first` and then by `second`, so the plain sort puts
the people who leave before the people who board.

```cpp run like=predict1
int main() {
    vector<vector<int>> rides = {{1, 5, 4}, {5, 8, 3}};
    vector<pair<int, int>> events;
    for (const auto& ride : rides) {
        int board = ride[0], leave = ride[1], people = ride[2];
        events.push_back({board, people});
        events.push_back({leave, -people});
    }
    sort(events.begin(), events.end());
    int load = 0;
    vector<int> loads;
    for (auto [floor, change] : events) {
        load += change;
        loads.push_back(load);
    }
    cout << show(loads) << "\n";
}
```

When a touch counts as an overlap, those who arrive must come first. Then the order needs its own function:

```cpp
vector<pair<int, int>> events = {{5, -4}, {5, 3}, {1, 4}};
sort(events.begin(), events.end(), [](const auto& a, const auto& b) {
    return a.first != b.first ? a.first < b.first : a.second > b.second;  // larger change first
});
```

Three things to know:

- A comparator that looks only at `first` leaves the order at one moment open. `sort` is not stable, so the answer may
  even change from one compiler to the next.
- `map<int, int> change;` with `change[board] += people; change[leave] -= people;` is the short form: the keys come
  out sorted. All changes at one moment are added up before you look, so this fits only when a touch is no overlap.
- With two sorted lists, check both positions before you read: `while (i < a.size() && j < b.size())`. Reading `a[i]`
  past the end is undefined behaviour, and often it seems to work.
