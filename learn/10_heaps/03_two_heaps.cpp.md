## In C++

Two heaps that face each other need no minus signs here. The lower group is a max-heap, the upper group a min-heap,
and the types say so:

```cpp
priority_queue<int> rest;                              // the highest of the lower group on top
priority_queue<int, vector<int>, greater<>> prize;     // the lowest of the upper group on top
```

The other pair, first wait and then compete, has two min-heaps:

```cpp run like=run2
using Job = tuple<int, int, char>;
using MinHeap = priority_queue<Job, vector<Job>, greater<>>;

int main() {
    vector<Job> jobs = {{0, 5, 'A'}, {1, 4, 'B'}, {2, 1, 'C'}, {3, 2, 'D'}, {20, 1, 'E'}};
    MinHeap future(jobs.begin(), jobs.end());  // (arrives, pages, name): the next arrival on top
    MinHeap present;                           // (pages, arrives, name): the shortest job on top
    int now = 0;
    string sep = "[";
    while (!future.empty() || !present.empty()) {
        if (present.empty()) now = max(now, get<0>(future.top()));  // wait for the next arrival
        while (!future.empty() && get<0>(future.top()) <= now) {    // who has arrived crosses over
            auto [arrives, pages, name] = future.top();
            future.pop();
            present.push({pages, arrives, name});
        }
        auto [pages, arrives, name] = present.top();
        present.pop();
        cout << sep << "'" << name << "'";
        sep = ", ";
        now += pages;                          // the printer is busy until then
    }
    cout << "]\n";
}
```

Four things to know:

- An item crosses the border in two calls: `prize.push(rest.top()); rest.pop();`. In the opposite order the item is
  lost.
- `rest.size() - prize.size()` is unsigned. If `prize` is larger, the result is a huge number and not -1. Compare with
  `ssize`, or write the test as a sum.
- A `priority_queue` cannot remove an item from the middle. If old items must leave, use two `multiset`s, where
  `erase` of an iterator removes one item. `erase(value)` removes all equal ones.
- A `priority_queue` built from two iterators costs O(n), like `heapify`. A push for every item costs O(n log n).
