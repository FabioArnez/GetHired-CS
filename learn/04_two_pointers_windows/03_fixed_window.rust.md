## In Rust

The three steps are the same. The first window is a real slice, `&nums[..k]`, which copies nothing.

```rust run like=trace1
fn best_window_sum(nums: &[i32], k: usize) -> i64 {
    // 1. build the first window
    let mut total: i64 = nums[..k].iter().map(|&x| i64::from(x)).sum();
    let mut best = total;                 // 3. record
    for i in k..nums.len() {              // 2. slide: position i enters
        total += i64::from(nums[i]);      //    add the entering item
        total -= i64::from(nums[i - k]);  //    take off the leaving item
        best = best.max(total);           // 3. record
    }
    best
}

fn main() {
    println!("{}", best_window_sum(&[3, 5, 1, 6, 2, 7], 3));
}
```

When the window state is a map of counts, a count that reaches 0 has to go:

```rust part
let count = counts.get_mut(&leaving).unwrap(); // it is in the window, so it has a count
*count -= 1;
if *count == 0 {
    counts.remove(&leaving); // now counts.len() is the number of different values
}
```

Three things to know:

- `nums[..k]` panics when `k` is larger than the slice. A Python slice would just be shorter. `nums.get(..k)` returns an
  `Option` instead.
- `nums.windows(k)` gives every window as a slice, and it panics for `k == 0`. It is handy for `k == 2`. A
  `w.iter().sum()` on each window reads k values every time, which is O(n * k).
- `sum()` needs to know its result type: `let total: i64 = ...` or `.sum::<i64>()`. It cannot add `i32` values into an
  `i64`, hence the `map`.
