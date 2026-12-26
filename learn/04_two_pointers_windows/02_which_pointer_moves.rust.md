## In Rust

Two positions, one in each slice. The rule that decides who leaves is the same comparison.

```rust run like=trace1
fn closest_across(a: &[i32], b: &[i32]) -> u32 {
    let (mut i, mut j) = (0, 0);                // one pointer in each slice
    let mut best = a[0].abs_diff(b[0]);
    while i < a.len() && j < b.len() {
        best = best.min(a[i].abs_diff(b[j]));   // 1. look at the current pair
        if a[i] < b[j] {
            i += 1; // 2. a[i] leaves: no b still to come is closer to it than b[j]
        } else {
            j += 1; // 2. b[j] leaves: no a still to come is closer to it than a[i]
        }
    }
    best
}

fn main() {
    println!("{}", closest_across(&[2, 9, 14], &[5, 6, 13, 21]));
}
```

For "fix one, then two pointers on the rest", sort first and skip a fixed value that was there in the round before:

```rust part
nums.sort_unstable();
for i in 0..nums.len().saturating_sub(2) {
    if i > 0 && nums[i] == nums[i - 1] {
        continue; // the same fixed value: the same answers
    }
    let (mut lo, mut hi) = (i + 1, nums.len() - 1); // two pointers on the rest
```

Three things to know:

- Sorting needs `&mut [i32]` or a vector of your own. From a `&[i32]` make a copy first: `let mut a = nums.to_vec();`.
  The signature tells the caller whether the data will be reordered.
- `a.abs_diff(b)` gives the distance as a `u32` and cannot overflow. `(a - b).abs()` can, because the subtraction comes
  first.
- Test the bounds before you read: `while lo < hi && nums[lo] == nums[lo - 1]`. `&&` stops at the first false part. In the
  other order the last round can panic.
