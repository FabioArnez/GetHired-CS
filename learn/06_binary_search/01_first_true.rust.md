## In Rust

The loop is the same. The test is a closure, and positions are `usize`.

```rust run like=predict2
fn first_true(n: usize, ok: impl Fn(usize) -> bool) -> usize {
    let (mut lo, mut hi) = (0, n);    // 2. set the range; n means "no position passes"
    while lo < hi {
        let mid = lo + (hi - lo) / 2; // 3. look at the middle
        if ok(mid) {                  // 1. the test
            hi = mid;                 // 4. mid passes: keep it, drop everything to its right
        } else {
            lo = mid + 1;             // 4. mid fails: drop it and everything to its left
        }
    }
    lo                                // 5. the first position that passes, or n
}

fn main() {
    let nums = [4, 8, 15, 16, 23, 42];
    println!("{}", first_true(nums.len(), |i| nums[i] >= 16));
    println!("{}", first_true(nums.len(), |i| nums[i] >= 100));
    println!("{}", first_true(nums.len(), |i| nums[i] >= 0));
}
```

A sorted slice has this search as a method, `partition_point`. It serves for both functions of `bisect`:

```rust
fn how_many(nums: &[i32], x: i32) -> usize {
    let first = nums.partition_point(|&v| v < x);  // bisect_left: the first value >= x
    let after = nums.partition_point(|&v| v <= x); // bisect_right: the first value > x
    after - first
}
```

Three things to know:

- `partition_point` wants the answers the other way round: yes first, then no. It returns the first position that says
  **no**. So the closure describes the part in front of the boundary.
- `nums.binary_search(&x)` returns a `Result`: `Ok(position)` if `x` is there, `Err(position)` with the place where it
  would go in. With repeated values, `Ok` can be any of the equal positions, not the first.
- "The last position that passes" is `after - 1`, and for `after == 0` this subtraction panics, because a `usize` has
  no -1. `after.checked_sub(1)` returns an `Option` instead: `None` means "there is none".
