## In Rust

Nothing changes in the four steps. What needs care is the right end of the range, because positions are `usize`.

```rust run like=predict1
fn peak_position(nums: &[i32]) -> usize {
    let (mut lo, mut hi) = (0, nums.len() - 1); // 1. the peak is one of the positions lo to hi
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if nums[mid] > nums[mid + 1] {          // 2. the question at mid: is it falling here?
            hi = mid;                           // 3. yes: the peak is mid or to its left
        } else {
            lo = mid + 1;                       // 3. no, still rising: the peak is right of mid
        }
    }
    lo                                          // 4. mid < hi in every round, so mid + 1 exists
}

fn main() {
    let (a, b, c) = ([3, 5, 9, 6, 2, 1], [1, 2, 5, 9], [9, 5, 2]);
    println!("{} {} {}", peak_position(&a), peak_position(&b), peak_position(&c));
}
```

Three things to know:

- `nums.len() - 1` panics for an empty slice: a `usize` cannot go below 0. Say "the list is not empty", or return an
  `Option<usize>` and begin with `let mut hi = nums.len().checked_sub(1)?;`.
- The pair `hi = mid` and `lo = mid + 1` never subtracts, so it is safe with `usize`. The other common loop, with
  `hi = mid - 1`, panics when `mid` is 0.
- `partition_point` hands your closure one **value**, not its position. A question that also looks at a neighbour
  needs your own loop. A wrong index in it panics with the position and the length, so you see at once where it went
  wrong.
