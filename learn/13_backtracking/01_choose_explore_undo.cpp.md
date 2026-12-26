## In C++

The search of the trace, with the parts 2 and 3. A function inside a function is a lambda. To call itself, it needs a
name with a full type: `function<void(int)>` means "takes an int, returns nothing".

```cpp run like=trace1
vector<vector<int>> sums(int n) {
    vector<vector<int>> result;
    vector<int> path;  // ONE vector for the whole search

    function<void(int)> extend = [&](int left) {  // left: what the parts still have to add up to
        if (left == 0) {
            result.push_back(path);  // the path is complete: record a copy of it
            return;
        }
        for (int part : {2, 3}) {
            if (part <= left) {
                path.push_back(part);  // choose
                extend(left - part);   // explore
                path.pop_back();       // undo
            }
        }
    };

    extend(n);
    return result;
}

int main() {
    cout << show(sums(6)) << "\n";
}
```

`[&]` lets the lambda use `path`, `result` and `extend` themselves, not copies of them. The search depends on that.

Three things to know:

- `push_back(path)` always stores a copy, so nothing like `path[:]` is needed. The bug of the lesson, a result full of
  empty lists, comes back only if you store pointers to `path`.
- A parameter `vector<int> path` in place of the shared one needs no undo, because every call has its own copy. It is
  easy to get right, and it costs a copy at every call, not only at every result.
- Each call through `function<..>` costs a little more than a plain call. When the time is short, write a separate
  recursive function with `vector<int>& path` and `vector<vector<int>>& result` as parameters.
