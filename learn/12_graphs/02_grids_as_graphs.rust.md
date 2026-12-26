## In Rust

The fill of the lesson that writes its mark into the grid. A `String` cannot be indexed, so the rows are lists of bytes,
and a cell is written `b'.'`.

```rust run like=predict2
fn flood(grid: &mut [Vec<u8>], r: usize, c: usize) {
    let (rows, cols) = (grid.len(), grid[0].len());
    grid[r][c] = b'~';
    let mut stack = vec![(r, c)];
    while let Some((r, c)) = stack.pop() {
        for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let nr = r.wrapping_add_signed(dr); // 0 - 1 gives a very large number
            let nc = c.wrapping_add_signed(dc);
            if nr < rows && nc < cols && grid[nr][nc] == b'.' {
                grid[nr][nc] = b'~';
                stack.push((nr, nc));
            }
        }
    }
}

fn main() {
    let rows = [".#.", "..#", "#.."];
    let mut yard: Vec<Vec<u8>> = rows.iter().map(|row| row.bytes().collect()).collect();
    flood(&mut yard, 0, 0);
    for row in yard {
        println!("{}", String::from_utf8(row).unwrap());
    }
}
```

An index is a `usize`, and `0 - 1` in a `usize` panics. There are three usual ways round it:

```rust
let (r, rows) = (0_usize, 3_usize);
let wrapped = r.wrapping_add_signed(-1);    // a very large number: the test nr < rows refuses it
let checked = r.checked_add_signed(-1);     // None below 0
let signed = r as i32 - 1;                  // -1: test signed >= 0, then write signed as usize
assert!(wrapped >= rows && checked.is_none() && signed < 0);
```

Three things to know:

- With `wrapping_add_signed`, one test for each axis is enough. The test `nr >= 0` is always true for a `usize`.
- If the grid must stay as it is, use a table of marks: `vec![vec![false; cols]; rows]`. A `HashSet<(usize, usize)>`
  works as well, because a tuple has a hash, but it is slower.
- To read a grid of strings without changing it, `row.as_bytes()` gives a view that can be indexed. It copies nothing.
