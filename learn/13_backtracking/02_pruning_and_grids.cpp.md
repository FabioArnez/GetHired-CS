## In C++

The search for routes on the grid of the trace. The set `on_path` becomes a table of marks with the shape of the grid.

```cpp run like=trace1
int count_routes(const vector<string>& grid) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<bool>> on_path(rows, vector<bool>(cols));  // the cells of the route so far

    function<int(int, int)> walk = [&](int r, int c) {
        if (r == rows - 1 && c == cols - 1) return 1;  // the goal: one finished route
        on_path[r][c] = true;                          // mark
        int count = 0;
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;  // check: outside
            if (grid[nr][nc] == '#' || on_path[nr][nc]) continue;        // check: wall, or used
            count += walk(nr, nc);                                       // explore
        }
        on_path[r][c] = false;  // unmark
        return count;
    };

    return walk(0, 0);
}

int main() {
    cout << count_routes({"..", ".."}) << "\n";
}
```

For the queens, three vectors do the work of the three sets. An index cannot be negative, so `r - c` is moved up:

```cpp part
vector<bool> cols(n), down(2 * n - 1), up(2 * n - 1);
...
if (cols[c] || down[r - c + n - 1] || up[r + c]) continue;  // check
```

Three things to know:

- Every way out of the function must pass the line that unmarks. A `return` in the middle of the loop, for example when
  the first route is enough, leaves the cell marked.
- A mask in one `int` is a set of up to 31 small numbers: `mask | (1 << c)` adds c, and `mask & (1 << c)` asks for it.
  Hand it on by value and there is nothing to undo.
- C++ is perhaps fifty times faster than Python here. For a search that grows by a factor of four with every row, that
  is worth about three more rows. The check is worth more.
