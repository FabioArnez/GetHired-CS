## In C++

The heap is `priority_queue`, and it turns the rule of `heapq` round: the **largest** item is on top. For the smallest
on top, name the comparator `greater<>`. The type of the container then has to be written too, because it stands before
it.

```cpp run like=predict3
int main() {
    using Job = pair<int, string>;
    priority_queue<Job, vector<Job>, greater<>> heap;  // the smallest pair is on top
    heap.push({2, "send"});
    heap.push({1, "write"});
    heap.push({2, "plan"});
    heap.push({1, "call"});
    vector<string> order;
    while (!heap.empty()) {
        order.push_back(heap.top().second);  // look first ...
        heap.pop();                          // ... then remove: pop returns nothing
    }
    cout << show(order) << "\n";
}
```

| Python | C++ | cost |
|---|---|---|
| `heapq.heapify(items)` | `priority_queue<int> heap(v.begin(), v.end());` | O(n), and here a copy |
| `heapq.heappush(heap, x)` | `heap.push(x)` | O(log n) |
| `heap[0]` | `heap.top()` | O(1) |
| `heapq.heappop(heap)` | `heap.top()`, then `heap.pop()` | O(log n) |

Three things to know:

- For the largest first, use the plain `priority_queue<int>`. Do not negate the values as in Python.
- A comparator of your own answers "does a come out **after** b?". That is why `less` puts the largest on top and
  `greater` the smallest. If the order comes out the wrong way round, look here first.
- You cannot loop over a `priority_queue`, and you cannot change or remove an item in the middle. When a priority
  changes, push the item again and skip the old copy when it comes out. `make_heap`, `push_heap` and `pop_heap` work on
  a plain vector, as `heapq` does.
