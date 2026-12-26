```rust
pub fn pair_with_sum(a: &[i32], target: i32) -> Option<(usize, usize)> {
    let (mut lo, mut hi) = (0, a.len().checked_sub(1)?);  // an empty slice: None, where 0 - 1 would panic
    while lo < hi {
        let s = a[lo] + a[hi];
        if s == target {
            return Some((lo, hi));
        }
        if s < target {
            lo += 1; // a[lo] is too small even with the largest partner: discard it
        } else {
            hi -= 1; // a[hi] is too big even with the smallest partner: discard it
        }
    }
    None
}
```

```rust
pub fn keep_in_place(a: &mut Vec<i32>, keep: impl Fn(i32) -> bool) {
    let mut write = 0;
    for read in 0..a.len() {
        if keep(a[read]) {     // dedup a sorted Vec: write == 0 || a[read] != a[write - 1]
            a[write] = a[read];  // values that are not Copy: a.swap(write, read)
            write += 1;
        }
    }
    a.truncate(write);         // the library has both: a.retain(|&x| ...) and a.dedup()
}
```
