## In Rust

The type is `VecDeque<usize>`, with `push_back`, `pop_back`, `pop_front`, `front()` and `back()`. All of them are O(1), and
the last four return an `Option`.

```rust run like=trace2
use std::collections::VecDeque;

fn best_lowest(prices: &[i32], k: usize) -> Option<i32> {
    let mut window: VecDeque<usize> = VecDeque::new(); // the candidates; prices rise front to back
    let mut best = None;
    for (j, &x) in prices.iter().enumerate() {
        while window.back().is_some_and(|&i| prices[i] >= x) {
            window.pop_back();                  // 1. drop from the back what the new item beats
        }
        window.push_back(j);                    // 2. append the new item at the back
        if window[0] + k <= j {
            window.pop_front();                 // 3. drop from the front what has left the window
        }
        if j + 1 >= k {                         // the window is full
            best = best.max(Some(prices[window[0]])); // 4. read the front
        }
    }
    best
}

fn main() {
    println!("{:?}", best_lowest(&[5, 2, 6, 4, 7, 6], 3));
}
```

Three things to know:

- The lesson's test `window[0] <= j - k` panics in the first rounds, because a `usize` cannot go below 0. Move `k` to the
  other side: `window[0] + k <= j`. In the same way, `j >= k - 1` becomes `j + 1 >= k`.
- `best.max(Some(..))` works for the largest value, because `None` is smaller than every `Some`. For the smallest value it
  does not: `best.min(..)` stays `None`.
- `Vec` has no `pop_front`. `v.remove(0)` moves all the other elements, O(n) each time.
