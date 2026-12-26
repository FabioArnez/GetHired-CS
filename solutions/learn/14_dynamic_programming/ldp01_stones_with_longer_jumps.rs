// ldp01 · Stepping Stones with Longer Jumps

pub fn cheapest_crossing(heights: &[i32], k: usize) -> i32 {
    let n = heights.len();
    let mut dp: Vec<i32> = vec![0; n]; // 1. what a cell means: dp[i] is the cheapest cost from stone 0 to stone i
    // 3. where it starts: dp[0] = 0 is there already, you stand on stone 0 for nothing
    // 4. the order: left to right
    for i in 1..n {
        // 2. which earlier cells it needs: the last jump came from one of the k stones before stone i
        //    (fewer near the start). Set dp[i] to the cheapest of those ways.
        // >>> SOLUTION
        let mut best = i32::MAX;
        for j in i.saturating_sub(k)..i {
            best = best.min(dp[j] + (heights[i] - heights[j]).abs());
        }
        dp[i] = best;
        // <<< SOLUTION
    }
    // 5. where the answer is: return it.
    // >>> SOLUTION
    dp[n - 1]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * k) time, O(n) space.
// * i.saturating_sub(k) is i - k, but 0 when that would be negative. So the range holds the k stones before i, or
//   fewer near the start. With a plain i - k the program panics there.
// * The loop runs over the positions j themselves, not over the length of the jump. Then no index has to be
//   calculated inside it.
// * dp[i] is written after the loop. An iterator over dp[..i] that is still in use would forbid the write: dp would
//   be borrowed.
// * i32::MAX is only compared. dp[j] always holds a real cost, so the addition cannot overflow.
// <<< HIDE
