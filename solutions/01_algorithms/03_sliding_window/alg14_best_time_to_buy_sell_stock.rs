// alg14 · Best Time to Buy and Sell Stock

pub fn max_profit(prices: &[i32]) -> i32 {
    // >>> SOLUTION
    let mut lowest = i32::MAX; // cheapest price so far (the best day to have bought)
    let mut best = 0; // not trading is always allowed
    for &p in prices {
        lowest = lowest.min(p); // first, so that p - lowest is never negative (selling on the same day gives 0)
        best = best.max(p - lowest);
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Starting with i32::MAX covers the empty slice without a special case; prices[0] would panic there.
// * With unsigned prices (u32), p - lowest would panic in a debug build if the two lines were swapped. saturating_sub
//   stops at 0.
// * As a fold: prices.iter().fold((i32::MAX, 0), |(low, best), &p| (low.min(p), best.max(p - low.min(p)))). Correct,
//   but the loop is easier to explain.
// * &[i32] borrows: the caller keeps the prices. A parameter Vec<i32> would take them away for no reason.
// <<< HIDE
