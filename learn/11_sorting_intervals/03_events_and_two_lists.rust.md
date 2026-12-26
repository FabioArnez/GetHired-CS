## In Rust

An event is a tuple. Tuples are compared as in Python, by the first item and then by the second, so the plain sort
puts the people who leave before the people who board.

```rust run like=predict1
fn main() {
    let rides = [[1, 5, 4], [5, 8, 3]];
    let mut events = vec![];
    for [board, leave, people] in rides {
        events.push((board, people));
        events.push((leave, -people));
    }
    events.sort();
    let mut load = 0;
    let mut loads = vec![];
    for (_floor, change) in events {
        load += change;
        loads.push(load);
    }
    println!("{loads:?}");
}
```

When a touch counts as an overlap, those who arrive must come first. `Reverse` turns the order of one part of the key
around:

```rust
use std::cmp::Reverse;

let mut events = vec![(5, -4), (5, 3), (1, 4)];
events.sort_by_key(|&(floor, change)| (floor, Reverse(change))); // larger change first
```

Three things to know:

- The changes must have a signed type. With `u32` for the people, `-people` does not compile, and `load - people`
  panics in a debug build as soon as the result would be negative.
- `BTreeMap` is the short form of the list of events: `*change.entry(board).or_insert(0) += people;`, and the keys
  come out sorted. All changes at one moment are added up before you look, so this fits only when a touch is no
  overlap.
- With two sorted lists, `while let (Some(x), Some(y)) = (a.get(i), b.get(j))` checks both positions and reads both
  values in one line. `a[i]` past the end panics.
