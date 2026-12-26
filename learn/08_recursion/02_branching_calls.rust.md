## In Rust

The tree of calls is the same. The slice goes down as a shared reference, and only the positions change.

```rust run like=trace1
fn largest(nums: &[i32], lo: usize, hi: usize) -> i32 {
    if lo == hi {
        return nums[lo];                      // base case: a range of one value
    }
    let mid = lo + (hi - lo) / 2;
    let left = largest(nums, lo, mid);        // smaller call 1: the left half
    let right = largest(nums, mid + 1, hi);   // smaller call 2: the right half
    left.max(right)                           // one step: the larger of the two answers
}

fn main() {
    println!("{}", largest(&[3, 5, 8, 9, 1], 0, 4));
}
```

When the same call comes again and again, hand a memory down as well. It is a `&mut`, because every call writes into
the same map:

```rust
use std::collections::HashMap;

fn seq(n: u32, known: &mut HashMap<u32, u64>) -> u64 {
    if n < 2 {
        return 1;
    }
    if let Some(&value) = known.get(&n) {
        return value;
    }
    let value = seq(n - 1, known) + 2 * seq(n - 2, known);
    known.insert(n, value);
    value
}
```

Three things to know:

- `known.entry(n).or_insert_with(|| seq(n - 1, known) + ..)` does not compile: `entry` holds the map while the closure
  wants to use it too (E0500). Ask, compute, then insert, as above.
- `seq(n - 1, known)` lends the same `&mut` to each call in turn. You do not write `&mut known` again, because `known`
  is a reference already.
- With slices you can pass a half itself: `let (a, b) = nums.split_at(mid);` costs O(1), and each call then has one
  parameter and no positions. Take care that both halves are shorter than the whole, or the recursion never ends.
