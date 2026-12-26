## In C++

A matrix is a `vector<vector<int>>`, and `m[r][c]` means the same. To change it in place, take it by reference.

```cpp run like=trace2
void mirror_left_right(vector<vector<int>>& m) {
    int rows = m.size(), cols = m[0].size();
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols / 2; ++c) {  // half of the row: each pair once
            int p = cols - 1 - c;
            swap(m[r][c], m[r][p]);
        }
    }
}

int main() {
    vector<vector<int>> m = {{1, 2, 3, 4, 5}, {6, 7, 8, 9, 10}};
    mirror_left_right(m);
    cout << show(m) << "\n";
}
```

A new matrix gets its size and its first value when it is made: rows first, then the columns of one row. An assignment
copies all rows:

```cpp
int rows = 2, cols = 3;
vector<vector<int>> grid(rows, vector<int>(cols, 0));
auto other = grid;  // a full copy: two matrices from here on
other[1][2] = 7;    // grid[1][2] is still 0
```

Four things to know:

- `m[-1]` is not the last row and not an error. It reads memory outside the vector: undefined behaviour. So a position
  that may lie outside is tested before it is used as an index. `m.at(r).at(c)` checks and throws `out_of_range`.
- `vector<int>(cols, 0)` is copied into each row, so the rows are separate. The trap of `[[0] * 3] * 2` does not exist
  here. The opposite trap does: `auto row = m[0];` is a copy, and a change to it does not reach `m`. Write
  `auto& row`.
- `m[0].size()` needs a first row. Handle the empty matrix before that line.
- Walk row by row where the order is free: the cells of a row lie side by side in memory. On a large matrix, a walk
  down the columns can take several times as long.
