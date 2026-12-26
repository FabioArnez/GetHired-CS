## In Rust

The memory that holds a number per value is a `HashMap<i32, i32>`. `entry(x).or_insert(0)` gives access to the count of
`x`, and stores a 0 first if `x` is new.

```rust run like=predict1
use std::collections::HashMap;

fn most_common(nums: &[i32]) -> (i32, i32) {
    let mut counts = HashMap::new();
    for &x in nums {
        *counts.entry(x).or_insert(0) += 1; // one pass to count
    }
    let (mut best, mut best_count) = (0, 0);
    for (&x, &count) in &counts {           // one pass over the counts
        if count > best_count {
            (best, best_count) = (x, count);
        }
    }
    (best, best_count)
}

fn main() {
    println!("{:?}", most_common(&[5, 2, 5, 9, 2, 5]));
}
```

For groups, the value is a vector. `or_default()` creates an empty one the first time a key is used:

```rust
use std::collections::HashMap;

fn by_length<'a>(words: &[&'a str]) -> HashMap<usize, Vec<&'a str>> {
    let mut groups: HashMap<usize, Vec<&str>> = HashMap::new(); // length -> words
    for &w in words {
        groups.entry(w.len()).or_default().push(w);
    }
    groups
}
```

Three things to know:

- `counts[&x]` panics when `x` is missing. To read a count that may not exist, write
  `counts.get(&x).copied().unwrap_or(0)`.
- A key needs `Hash` and `Eq`. Integers, `char`, `String`, and tuples, arrays and vectors of them have both, so
  `(i32, i32)` or `[u8; 26]` is a key without extra work. `f64` has neither.
- `entry` takes the key itself, not a reference. With `String` keys that means `entry(w.clone())`, or a map that borrows
  its keys, `HashMap<&str, i32>`.
