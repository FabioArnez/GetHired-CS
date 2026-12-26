```rust
pub fn merge_intervals(mut intervals: Vec<Vec<i32>>) -> Vec<Vec<i32>> { // takes the list: free to sort it
    intervals.sort_unstable_by_key(|iv| iv[0]);
    let mut out: Vec<Vec<i32>> = vec![];
    for iv in intervals {
        match out.last_mut() {
            Some(last) if iv[0] <= last[1] => last[1] = last[1].max(iv[1]),  // max: a nested interval must not shrink it
            _ => out.push(iv),
        }
    }
    out
}
```

```rust part
let mut i = 0;
while i < n && intervals[i][1] < new_start { i += 1; }  // 1) entirely before: copy
while i < n && intervals[i][0] <= new_end { i += 1; }   // 2) overlapping: widen new_start / new_end
// append the widened interval, then 3) copy the rest: out.extend_from_slice(&intervals[i..])
```

```rust
pub fn intersections(a: &[Vec<i32>], b: &[Vec<i32>]) -> Vec<Vec<i32>> {
    let (mut i, mut j) = (0, 0);
    let mut out = vec![];
    while i < a.len() && j < b.len() {
        let (lo, hi) = (a[i][0].max(b[j][0]), a[i][1].min(b[j][1]));
        if lo <= hi {
            out.push(vec![lo, hi]);
        }
        if a[i][1] < b[j][1] {        // advance the one that ENDS first: it has no partners left
            i += 1;
        } else {
            j += 1;
        }
    }
    out
}
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn rooms_needed(mut intervals: Vec<Vec<i32>>) -> usize {
    intervals.sort_unstable();
    let mut ends = BinaryHeap::new();  // end times of the rooms in use; Reverse: the earliest on top
    for iv in &intervals {
        if ends.peek().is_some_and(|&Reverse(end)| end <= iv[0]) {
            ends.pop();                // the room that frees first is free by now
        }
        ends.push(Reverse(iv[1]));
    }
    ends.len()
}
```
