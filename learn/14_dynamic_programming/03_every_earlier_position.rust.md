## In Rust

The tower of the trace. Each cell looks back at all earlier cells, and the answer is the largest cell.

```rust run like=trace1
fn tallest_tower(weights: &[i32], heights: &[i32]) -> Option<i32> {
    let n = weights.len();
    let mut best = vec![0; n]; // 1. best[i]: the tallest tower with box i on top
    // 4. left to right
    for i in 0..n {
        best[i] = heights[i]; // 3. box i on the floor
        // 2. every earlier box j that may carry box i
        for j in 0..i {
            if weights[j] > weights[i] {
                best[i] = best[i].max(best[j] + heights[i]);
            }
        }
    }
    best.into_iter().max() // 5. the largest cell; None if there is no box
}

fn main() {
    println!("{:?}", tallest_tower(&[5, 8, 3, 6, 4], &[2, 3, 4, 2, 1]));
}
```

For the second shape, splitting a row, the cells start at "no way found yet". A whole number has no infinity, so you
choose one:

```rust
const INF: i32 = 1_000_000_000; // larger than every real cost, and INF + INF still fits in an i32
let n = 4;
let mut cost = vec![INF; n + 1];
cost[0] = 0;
```

Three things to know:

- `i32::MAX` in place of `INF` is safe only as long as nothing is added to a cell that is still unknown: `i32::MAX + 1`
  panics in a debug build. `saturating_add` stays at the maximum. `Option<i32>` says "unknown" in the type.
- `max()` on an iterator returns an `Option`, because there may be no element. `max` between two numbers is another
  method: `a.max(b)`.
- `for x in &best[..i]` borrows `best`, so `best[i] = ..` does not compile inside that loop. Use indices, as above, or
  collect the new value in a local variable and write it after the loop.
