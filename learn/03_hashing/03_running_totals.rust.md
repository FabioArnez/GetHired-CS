## In Rust

The program is the same line by line. The memory is a `HashSet`, and the running total is an `i64`.

```rust run like=run2
use std::collections::HashSet;

fn has_zero_stretch(nums: &[i32]) -> bool {
    let mut seen = HashSet::from([0i64]); // 1. create the memory: before any value, the total is 0
    let mut total = 0;
    for &x in nums {                      // 2. walk the input once
        total += i64::from(x);            //    the running total after this value
        if seen.contains(&total) {        // 3. ask the memory first
            return true;
        }
        seen.insert(total);               // 4. then remember the current total
    }
    false
}

fn main() {
    println!("{:?}", has_zero_stretch(&[4, -1, 2, -1, 6]));
    println!("{:?}", has_zero_stretch(&[1, 2, 3]));
    println!("{:?}", has_zero_stretch(&[2, -2, 5]));
}
```

The table of running totals, for many questions about sums:

```rust
fn build_prefix(nums: &[i32]) -> Vec<i64> {
    let mut prefix = vec![0; nums.len() + 1]; // n + 1 entries
    for (i, &x) in nums.iter().enumerate() {
        prefix[i + 1] = prefix[i] + i64::from(x);
    }
    prefix // the sum of nums[i..j] is prefix[j] - prefix[i]
}
```

Three things to know:

- A sum needs more room than its values: 100 000 values of 10^9 add up to 10^14, far more than an `i32` holds. A debug
  build panics when a sum overflows. A release build wraps around and goes on with a wrong total.
- There is no index `-1`. The last entry is `prefix[prefix.len() - 1]`, or `prefix.last()`, which gives an `Option`.
- `i..j` leaves `j` out, like a Python slice, so the stretch `nums[i..j]` and the subtraction use the same two numbers.
  For a question that includes its last position, `i..=j`, the subtraction reads `prefix[j + 1]`.
