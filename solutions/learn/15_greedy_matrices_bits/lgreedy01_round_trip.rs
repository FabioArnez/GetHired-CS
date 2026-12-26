// lgreedy01 · Round Trip on a Ring Road
//
// 10^5 amounts can add up to more than an `i32` holds, so the sums are `i64`.

pub fn round_trip_start(fuel: &[i32], cost: &[i32]) -> Option<usize> {
    let mut start = 0; // the candidate: the station the drive would begin at
    let mut tank: i64 = 0; // what the candidate has left after the legs driven so far
    let mut total: i64 = 0; // fuel taken on minus fuel burned over all the legs, whatever the start
    for i in 0..fuel.len() {
        let gain = i64::from(fuel[i] - cost[i]);
        total += gain;
        // 1. extend: the candidate drives leg i
        tank += gain;
        // 2. test and restart: if the candidate ran dry on leg i, the next station becomes the candidate
        // >>> SOLUTION
        if tank < 0 {
            start = i + 1;
            tank = 0;
        }
        // <<< SOLUTION
    }
    // 3. the ring: use `total` to decide whether any station works, and return the answer
    // >>> SOLUTION
    if total < 0 { None } else { Some(start) }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The amounts must be signed. With u32, fuel[i] - cost[i] panics in a debug build as soon as a leg burns more than
//   the station gives.
// * (total >= 0).then_some(start) is a short form of the last line.
// * The loop can run over fuel.iter().zip(cost).enumerate() instead of positions. zip stops at the shorter list
//   without a word, so the two lengths should be equal.
// * start may become n after the last leg. Then total is negative, so this value is never returned.
// <<< HIDE
