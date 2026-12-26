## In C++

The picture and the index arithmetic are the same. The functions `make_heap`, `push_heap` and `pop_heap` work on a
plain `vector`, but they build a **max-heap**. For the min-heap of `heapq`, give `greater<>()` to every one of them:

```cpp run like=predict3
int main() {
    vector<int> h = {1, 6, 2, 9, 7, 5};  // a min-heap already

    h.push_back(4);  // 1. you take the next free slot ...
    push_heap(h.begin(), h.end(), greater<>());  // ... and the library sifts up

    pop_heap(h.begin(), h.end(), greater<>());  // 2. the smallest item goes to the END
    int smallest = h.back();
    h.pop_back();  // you take it off

    cout << smallest << " [";
    for (int i = 0; i < ssize(h); ++i) cout << (i ? ", " : "") << h[i];
    cout << "]\n";
}
```

Most answers do not touch the vector and use the container `priority_queue`. The largest item is on top, unless the
type says something else:

```cpp
priority_queue<int> largest_first;
priority_queue<int, vector<int>, greater<>> smallest_first;
```

Four things to know:

- `greater<>` gives the **smallest** item on top. The comparison answers "does a come further down than b?", so the
  names look reversed. This is the most common mistake with heaps in C++.
- `top()` and `pop()` on an empty `priority_queue` are undefined behaviour. There is no exception, so test `empty()`
  first.
- `pop()` returns nothing. Read `top()`, then call `pop()`.
- `(i - 1) / 2` is 0 for `i = 0`, because C++ rounds towards zero. Python's `//` gives -1. A loop that waits for a
  negative parent does not end in C++.
