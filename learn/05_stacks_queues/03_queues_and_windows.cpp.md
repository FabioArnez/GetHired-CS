## In C++

The type is `deque<int>`, with `push_back`, `pop_back`, `pop_front`, `front()` and `back()`. All of them are O(1).

```cpp run like=trace2
optional<int> best_lowest(const vector<int>& prices, int k) {
    deque<int> window;  // positions of the candidates; prices rise front to back
    optional<int> best;
    for (int j = 0; j < ssize(prices); ++j) {
        while (!window.empty() && prices[window.back()] >= prices[j]) {
            window.pop_back();                        // 1. drop from the back what is beaten
        }
        window.push_back(j);                          // 2. append the new item at the back
        if (window.front() <= j - k) window.pop_front();  // 3. drop from the front what has left
        if (j >= k - 1) {                             // the window is full
            int lowest = prices[window.front()];      // 4. read the front
            if (!best || lowest > *best) best = lowest;
        }
    }
    return best;
}

int main() {
    cout << show(best_lowest({5, 2, 6, 4, 7, 6}, 3)) << "\n";
}
```

Three things to know:

- `j - k` is negative in the first rounds. With `int` the test is then false, as it should be. If `j` or `k` is a `size_t`,
  the result is a huge number, and valid positions are dropped.
- `queue<T>` is the plain queue: `push`, `front()`, `pop()`. It has no way to remove from the back, so it is enough for
  "first come, first served", but not for the best of a window.
- `pop_front()` returns nothing, and `front()` on an empty deque is undefined behaviour. A `vector` has no `pop_front`:
  `v.erase(v.begin())` moves all the other elements, O(n) each time.
