## In Rust

The four parts are the same. The memory is a `HashSet`, and the answer is an `Option`.

```rust run like=predict1
use std::collections::HashSet;

fn first_repeat(nums: &[i32]) -> Option<i32> {
    let mut seen = HashSet::new();  // 1. create the memory
    for &x in nums {                // 2. walk the input once
        if seen.contains(&x) {      // 3. ask the memory first
            return Some(x);
        }
        seen.insert(x);             // 4. then remember the current value
    }
    None
}

fn main() {
    println!("{:?}", first_repeat(&[4, 7, 1, 7, 4]));
}
```

When you need a position, the memory is a `HashMap<i32, usize>`. Ask it with `get`:

```rust part
if let Some(&i) = seen_at.get(&partner) {
    return Some([i, j]);
}
seen_at.insert(x, j); // inserts, or replaces the old position
```

Three things to know:

- `contains` and `get` take a reference to the key, `insert` takes the key itself.
- `seen.insert(x)` returns `false` if the value was there already. `if !seen.insert(x) { return Some(x); }` asks and
  remembers in one step.
- `nums.contains(&x)` on a slice is the slow search again, hidden in one call.
