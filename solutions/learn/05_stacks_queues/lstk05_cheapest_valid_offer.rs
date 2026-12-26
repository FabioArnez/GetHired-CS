// lstk05 · The Cheapest Offer Still Valid
//
// The total can be larger than an `i32` holds, so the function returns an `i64`. `j` and `k` are `usize`: a subtraction
// that would go below 0 panics.
use std::collections::VecDeque;

pub fn total_cost(prices: &[i32], k: usize) -> i64 {
    let mut window: VecDeque<usize> = VecDeque::new(); // positions of the prices that can still be the lowest
    let mut total = 0; // the prices in the window rise from front to back
    for (j, &x) in prices.iter().enumerate() {
        // 1. Drop from the back what the new item beats: every position whose price is x or higher.
        // >>> SOLUTION
        while window.back().is_some_and(|&i| prices[i] >= x) {
            window.pop_back();
        }
        // <<< SOLUTION
        window.push_back(j); // 2. the new item joins at the back
        // 3. Drop from the front what has left the window: on day j only the days j - k + 1 to j are valid.
        // >>> SOLUTION
        if window[0] + k <= j {
            window.pop_front();
        }
        // <<< SOLUTION
        // 4. Read the front: it is the position of the lowest valid price. Add that price to `total`.
        // >>> SOLUTION
        total += i64::from(prices[window[0]]);
        // <<< SOLUTION
    }
    total
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time. Each position enters the deque once and leaves it at most once. O(k) space.
// * window[0] <= j - k panics on the first days, because j - k would go below 0. Move k to the other side:
//   window[0] + k <= j asks the same.
// * A VecDeque has an index, so window[0] is the front. It panics on an empty deque; front() returns an Option. Here
//   the position from step 2 is always inside.
// * is_some_and joins "not empty" with the test of the last price.
// * A BinaryHeap cannot remove the price that expires. It can only throw away old entries when they reach the top.
// <<< HIDE
