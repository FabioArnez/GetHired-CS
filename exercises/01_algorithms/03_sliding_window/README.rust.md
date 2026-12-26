```rust part
let (mut left, mut best) = (0, 0);
let mut state = State::new();             // counts, a set or a sum that describes s[left..=right]
for right in 0..s.len() {
    state.add(s[right]);
    while !state.valid() {                // shrink until valid again
        state.remove(s[left]);
        left += 1;
    }
    best = best.max(right + 1 - left);    // right - left + 1 would go below 0 for an empty window
}
```

```rust part
let (mut left, mut best) = (0, usize::MAX);  // usize::MAX at the end: no window was valid
for right in 0..s.len() {
    state.add(s[right]);
    while state.valid() {
        best = best.min(right + 1 - left);  // record BEFORE removing s[left]
        state.remove(s[left]);
        left += 1;
    }
}
```

```rust
use std::collections::VecDeque;

pub fn window_maxima(nums: &[i32], k: usize) -> Vec<i32> {
    let mut out = vec![];
    let mut dq: VecDeque<usize> = VecDeque::new();  // indices; values decreasing from front to back
    for (i, &x) in nums.iter().enumerate() {
        while dq.back().is_some_and(|&j| nums[j] <= x) {
            dq.pop_back();                // dominated: can never be a maximum again
        }
        dq.push_back(i);
        if dq[0] + k <= i {               // written without i - k, which could go below 0
            dq.pop_front();               // the front slid out of the window
        }
        if i + 1 >= k {
            out.push(nums[dq[0]]);
        }
    }
    out
}
```
