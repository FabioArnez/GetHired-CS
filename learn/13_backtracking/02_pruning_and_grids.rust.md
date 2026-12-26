## In Rust

The search for routes on the grid of the trace. The set `on_path` becomes a table of marks. The grid is lent for
reading, the marks are lent for changing, and both are handed on at every call.

```rust run like=trace1
fn walk(grid: &[&[u8]], r: usize, c: usize, on_path: &mut Vec<Vec<bool>>) -> i32 {
    let (rows, cols) = (grid.len(), grid[0].len());
    if (r, c) == (rows - 1, cols - 1) {
        return 1; // the goal: one finished route
    }
    on_path[r][c] = true; // mark
    let mut count = 0;
    for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
        let nr = r.wrapping_add_signed(dr); // below 0: a very large number, which is outside
        let nc = c.wrapping_add_signed(dc);
        if nr < rows && nc < cols && grid[nr][nc] != b'#' && !on_path[nr][nc] {
            count += walk(grid, nr, nc, on_path); // explore
        }
    }
    on_path[r][c] = false; // unmark
    count
}

fn main() {
    let grid = [b"..".as_slice(), b".."];
    let mut on_path = vec![vec![false; 2]; 2];
    println!("{}", walk(&grid, 0, 0, &mut on_path));
}
```

For the queens, three vectors do the work of the three sets. An index cannot be negative, so `r - c` is moved up:

```rust part
let (mut cols, mut down, mut up) = (vec![false; n], vec![false; 2 * n - 1], vec![false; 2 * n - 1]);
...
if cols[c] || down[r + n - 1 - c] || up[r + c] {
    continue; // check
}
```

Three things to know:

- In `r + n - 1 - c` the additions come first. `r - c + n - 1` has the same value, but with `usize` it panics as soon as
  c is larger than r.
- Every way out of the function must pass the line that unmarks. An early `return`, and also a `?`, leaves the cell
  marked.
- A mask in one `u32` is a set of up to 32 small numbers: `mask | 1 << c` adds c, and `mask & 1 << c != 0` asks for it.
  It is copied at every call, so there is nothing to undo and nothing to borrow.
