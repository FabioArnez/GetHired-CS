## In Rust

`sort` works in place on a slice, in O(n log n). The two functions of `bisect` are one here: `partition_point` returns
the first index for which the condition is false. The slice must be ordered so that all the "true" items stand in front.

```rust run like=predict4
fn main() {
    let nums = [10, 20, 20, 20, 30];
    let left = |x: i32| nums.partition_point(|&y| y < x); // bisect_left
    let right = |x: i32| nums.partition_point(|&y| y <= x); // bisect_right
    println!("{} {}", left(20), right(20));
    println!("{} {}", left(25), right(25));
    println!("{} {}", left(5), right(99));
}
```

`key=` is `sort_by_key`. For two criteria with different directions, chain two comparisons:

```rust
let mut words = vec!["pear", "nut", "kiwi", "fig"];
words.sort_by_key(|w| w.len()); // short words first; equal lengths keep their order
words.sort_by(|a, b| b.len().cmp(&a.len()).then(a.cmp(b))); // longer first, then alphabetical
```

Three things to know:

- `sort` is stable, as in Python. `sort_unstable` is usually faster and needs no extra memory. For plain numbers there
  is no difference in the result.
- `nums.binary_search(&x)` returns `Ok(i)` or `Err(i)`, where i is the place at which x would go. If x occurs several
  times, i may be **any** of its positions. For the first or the last one use `partition_point`.
- A vector of `f64` has no `sort()`, because NaN has no place in the order. Write `v.sort_by(|a, b| a.total_cmp(b))`.
