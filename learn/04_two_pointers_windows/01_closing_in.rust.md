## In Rust

The loop is the same. The two pointers are positions of type `usize`, and "no pair fits" is `None`.

```rust run like=trace1
fn best_pair_sum(nums: &[i32], limit: i32) -> Option<i32> {
    let (mut lo, mut hi) = (0, nums.len().saturating_sub(1)); // one pointer at each end
    let mut best = None;
    while lo < hi {                   // a pair needs two different positions
        let s = nums[lo] + nums[hi];  // 1. look at the two ends
        if s > limit {
            hi -= 1;                  // 2. nums[hi] is finished: too much with every partner left
        } else {
            best = best.max(Some(s)); // None is smaller than every Some
            lo += 1;                  // 2. nums[lo] is finished: this was its largest partner
        }
    }
    best
}

fn main() {
    println!("{:?}", best_pair_sum(&[2, 3, 5, 8, 11, 14], 12));
}
```

Three things to know:

- `nums.len() - 1` panics for an empty slice. `saturating_sub(1)` stops at 0, and then the loop does not run. An early
  `return` for the empty case does the same job.
- `hi -= 1` is safe inside `while lo < hi`, because `hi` is then at least 1. With `while lo <= hi` it panics when `hi` is 0.
- A `&str` has no positions: `s[lo]` does not compile. For text of plain ASCII take `let b = s.as_bytes();` and compare
  `b[lo]` with `b[hi]`. For other text collect the characters first: `let c: Vec<char> = s.chars().collect();`.
