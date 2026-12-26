## In Rust

A one-pass greedy is a plain loop with one or two numbers beside it. Nothing changes but the types.

```rust run like=predict2
fn cuts(far: &[usize]) -> Vec<usize> {
    let mut ends = vec![];
    let mut reach = 0; // the furthest position that anything so far is tied to
    for (i, &f) in far.iter().enumerate() {
        reach = reach.max(f);
        if i == reach {
            ends.push(i);
        }
    }
    ends
}

fn main() {
    println!("{:?}", cuts(&[0, 3, 2, 3, 5, 5]));
}
```

The summary of one side works in the same way. "No such day" is `None`:

```rust
fn first_wide_day(levels: &[i32], d: i32) -> Option<usize> {
    let (mut lowest, mut highest) = (levels[0], levels[0]);
    for (day, &x) in levels.iter().enumerate() {
        lowest = lowest.min(x);
        highest = highest.max(x);
        if highest - lowest >= d {
            return Some(day);
        }
    }
    None
}
```

Three things to know:

- Positions are `usize`, amounts are usually `i32` or `i64`, and Rust does not compare or add the two without a
  conversion. Here `far` holds positions, so `usize` fits everywhere.
- A number that can fall below zero must be signed. With `u32`, the subtraction itself panics in a debug build, before
  any test such as `battery < 0`.
- Start a running best with the first item, not with `0` or `i32::MIN`. With negative numbers 0 may beat every item,
  and `i32::MIN` plus a negative number overflows.
