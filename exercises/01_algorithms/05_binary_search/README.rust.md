```rust
use std::cmp::Ordering;

pub fn index_of(nums: &[i32], target: i32) -> Option<usize> {
    let (mut lo, mut hi) = (0, nums.len());  // invariant: if target is present, it is in nums[lo..hi]
    while lo < hi {                          // half-open: with lo..=hi, hi = mid - 1 would go below 0
        let mid = lo + (hi - lo) / 2;
        match nums[mid].cmp(&target) {
            Ordering::Equal => return Some(mid),
            Ordering::Less => lo = mid + 1,  // mid is excluded on both sides...
            Ordering::Greater => hi = mid,   // ...so the range always shrinks
        }
    }
    None                                     // (lo is now the insertion point)
}
```

```rust
/// Smallest x in lo..hi with pred(x) true, or hi if there is none.
/// Requires pred to be false...false true...true on lo..hi.
pub fn first_true(mut lo: i32, mut hi: i32, pred: impl Fn(i32) -> bool) -> i32 {
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if pred(mid) {
            hi = mid;                        // mid may be the answer: keep it
        } else {
            lo = mid + 1;                    // mid is false: the answer is to its right
        }
    }
    lo
}
```
