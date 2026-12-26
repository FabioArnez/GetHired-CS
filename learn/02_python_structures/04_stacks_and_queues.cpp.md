## In C++

A stack is a `vector` with `push_back`, `back` and `pop_back`. For a queue there is `queue`, a thin cover over `deque`
that shows only the two ends you need. Here is the help desk of the lesson:

```cpp run like=trace2
vector<string> served_order(const vector<optional<string>>& events) {
    queue<string> waiting;
    vector<string> served;
    for (const auto& event : events) {
        if (event) {
            waiting.push(*event);  // joins at the back
        } else if (!waiting.empty()) {
            served.push_back(waiting.front());  // look first ...
            waiting.pop();                      // ... then remove: pop returns nothing
        }
    }
    return served;
}

int main() {
    cout << show(served_order({"ed", "jo", nullopt, "kim", nullopt, nullopt, nullopt})) << "\n";
}
```

| Python | C++ | cost |
|---|---|---|
| `stack.append(x)`, `stack[-1]`, `stack.pop()` | `v.push_back(x)`, `v.back()`, `v.pop_back()` | O(1) |
| `queue.append(x)`, `queue[0]`, `queue.popleft()` | `d.push_back(x)`, `d.front()`, `d.pop_front()` | O(1) |
| `queue.appendleft(x)` | `d.push_front(x)` | O(1) |
| `queue[i]` | `d[i]` | O(1), in Python O(n) in the middle |

Three things to know:

- Every pop returns nothing. Taking an item always needs two steps: read it, then remove it. A reference to it (`auto&`)
  is invalid after the second step, so make a copy.
- Reading or popping an empty container is undefined behaviour. There is no `IndexError` that saves you: ask `empty()`
  first, on the left of `&&`.
- `stack<int>` exists too, with `push`, `top` and `pop`. A `vector` does the same, and you can also loop over it, which
  helps when the stack itself is the answer. A `deque` with `maxlen` does not exist: pop the front yourself when
  `size()` becomes too large.
