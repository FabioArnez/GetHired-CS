## In Rust

The idea does not change: write the count first, then the items. The reader takes a slice by its two positions and
copies it with `to_vec`.

```rust run like=trace1
fn main() {
    let flat = [2, 0, 3, 0, 3, 2, 2, 1];
    let mut groups: Vec<Vec<i32>> = Vec::new();
    let mut i = 0;
    while i < flat.len() {
        let count = flat[i] as usize; // a value of the list becomes a length
        let start = i + 1;
        let end = start + count;
        groups.push(flat[start..end].to_vec());
        i = end;
    }
    println!("{groups:?}");
}
```

For the writer, `extend_from_slice` appends a whole slice, as `extend` does:

```rust
let group = [0, 3];
let mut flat: Vec<i32> = Vec::new();
flat.push(group.len() as i32);
flat.extend_from_slice(&group);
```

Three things to know:

- A Python slice that goes past the end is just shorter. In Rust `flat[start..end]` panics. When the data comes from a
  file or a network, use `flat.get(start..end)`: it returns `None` for a wrong count, and you can report the error.
- `as usize` never fails. It turns -1 into a huge number without a word. `usize::try_from(n)` returns an error instead.
- Separators fail here for the same reason as in Python: `[""; 1].join(",")` and an empty list both give the empty text.
  Also as in Python, `"".split(',')` gives one empty piece, not zero pieces.
