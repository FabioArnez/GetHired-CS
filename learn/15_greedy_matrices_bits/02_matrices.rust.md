## In Rust

A matrix is a `Vec<Vec<i32>>`, and `m[r][c]` means the same. To change it in place, take it as `&mut`.

```rust run like=trace2
fn mirror_left_right(m: &mut Vec<Vec<i32>>) {
    for row in m.iter_mut() {
        let cols = row.len();
        for c in 0..cols / 2 { // half of the row: each pair once
            let p = cols - 1 - c;
            row.swap(c, p);
        }
    }
}

fn main() {
    let mut m = vec![vec![1, 2, 3, 4, 5], vec![6, 7, 8, 9, 10]];
    mirror_left_right(&mut m);
    println!("{m:?}");
}
```

A new matrix is `vec![vec![0; cols]; rows]`. To copy all rows, call `clone`. An assignment without it
moves the matrix to the new name:

```rust
let (rows, cols) = (2, 3);
let grid = vec![vec![0; cols]; rows];
let mut other = grid.clone(); // a full copy: two matrices from here on
other[1][2] = 7;              // grid[1][2] is still 0
```

Three things to know:

- `row.swap(c, p)` swaps inside one row. For cells in two different rows, `std::mem::swap(&mut m[a][b], &mut m[c][d])`
  does not compile, because it borrows `m` twice. Copy one value into a variable first. Whole rows are easy again:
  `m.swap(a, c)`.
- Positions are `usize`: `r - 1` with `r == 0` panics in a debug build. `r.checked_sub(1)` returns an `Option`
  instead. An index that is too large panics always: there is no `m[-1]` that quietly reads the last row.
- `vec![vec![0; cols]; rows]` clones the inner vector for each row, so the rows are separate. The trap of
  `[[0] * 3] * 2` does not exist here.
