// alg69 · Coin Change
//
// Coins and `amount` are never negative, so they are `usize`; the answer is an `i32` because of the -1. There is no
// recursion limit as in Python, but a recursion that is too deep crashes the program, so aim for a loop here as well.

pub fn coin_change(coins: &[usize], amount: usize) -> i32 {
    // >>> SOLUTION
    let mut best: Vec<Option<i32>> = vec![None; amount + 1]; // best[a]: fewest coins that sum to exactly a
    best[0] = Some(0);
    for a in 1..=amount {
        best[a] = coins
            .iter()
            .filter(|&&c| c <= a)
            .filter_map(|&c| best[a - c]) // the last coin was c; skip it when a - c is unreachable
            .min()
            .map(|fewest| fewest + 1);
    }
    best[amount].unwrap_or(-1)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(amount * k) time for k coins, O(amount) space.
// * None for "unreachable" needs no magic number, and the compiler makes you handle it. With i32::MAX instead, + 1
//   would overflow.
// * min on an iterator returns an Option, None when it is empty: exactly the case where no coin fits.
// * Do not take min over the Options themselves: None is smaller than every Some, so it would always win.
// * checked_sub joins the test and the subtraction: a.checked_sub(c) is None when the coin is too large.
// * Real code would return Option<u32>, not -1.
// <<< HIDE
