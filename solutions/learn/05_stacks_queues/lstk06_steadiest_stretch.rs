// lstk06 · The Steadiest Stretch

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn smallest_spread(readings: &[i32], k: usize) -> i32 {
    // >>> SOLUTION
    let mut low: VecDeque<usize> = VecDeque::new(); // positions; readings rise front to back: lowest in front
    let mut high: VecDeque<usize> = VecDeque::new(); // positions; readings fall front to back: highest in front
    let mut best = i32::MAX;
    for (j, &x) in readings.iter().enumerate() {
        while low.back().is_some_and(|&i| readings[i] >= x) {
            low.pop_back(); // 1. drop from the back what the new item beats
        }
        low.push_back(j); // 2. the new item joins at the back
        while high.back().is_some_and(|&i| readings[i] <= x) {
            high.pop_back(); // the same two steps with the comparison flipped
        }
        high.push_back(j);
        if low[0] + k <= j {
            low.pop_front(); // 3. drop from the front what has left the window
        }
        if high[0] + k <= j {
            high.pop_front();
        }
        if j + 1 >= k {
            best = best.min(readings[high[0]] - readings[low[0]]); // 4. the window is full: read the fronts
        }
    }
    best // k <= n, so at least one window was full
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time. Each position enters each deque once and leaves it at most once. O(k) space.
// * Every test is written without a subtraction: low[0] + k <= j and j + 1 >= k. With usize, j - k panics on the first
//   rounds.
// * low[0] is safe, because position j was just added. front() would return an Option.
// * There is no multiset in the standard library. A BTreeMap<i32, usize> from reading to count does the job:
//   first_key_value and last_key_value give the lowest and the highest, in O(log k) per step.
// * best could be an Option<i32>: then the function can also say that there was no full window.
// <<< HIDE
