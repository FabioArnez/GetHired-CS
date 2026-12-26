## In C++

The fill of the lesson that writes its mark into the grid. The grid is a `vector<string>`, so a cell is a `char`, and it
can be changed in place.

```cpp run like=predict2
void flood(vector<string>& grid, int r, int c) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    grid[r][c] = '~';
    vector<pair<int, int>> stack = {{r, c}};
    while (!stack.empty()) {
        auto [row, col] = stack.back();  // take a cell
        stack.pop_back();
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = row + dr, nc = col + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;  // outside
            if (grid[nr][nc] != '.') continue;                           // wall, or wet already
            grid[nr][nc] = '~';
            stack.emplace_back(nr, nc);
        }
    }
}

int main() {
    vector<string> yard = {".#.", "..#", "#.."};
    flood(yard, 0, 0);
    for (const string& row : yard) cout << row << "\n";
}
```

When the grid must stay as it is, the marks go into a table of the same shape:

```cpp
int rows = 3, cols = 5;
vector<vector<bool>> seen(rows, vector<bool>(cols));  // all false
seen[2][4] = true;
```

Three things to know:

- `grid[-1]` raises no error, and it is not the last row either. It reads memory outside the vector. Test the bounds
  before you read the cell.
- `unordered_set<pair<int, int>>` does not compile: the library has no hash for a pair. A table of marks is faster
  anyway. The other way is one number for each cell, `r * cols + c`.
- Keep `rows` and `cols` as `int`. If you compare an `int` that is -1 with `grid.size()`, it is turned into a very large
  number without a sign, and `nr < grid.size()` is false for a reason that you did not mean.
