// lhash06 · Shortest Stretch That Adds Up to a Target
//
// The values and the target lie between -10^9 and 10^9.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn shortest_stretch(nums: &[i32], target: i32) -> Option<usize> {
    // >>> SOLUTION
    let target = i64::from(target);
    let mut latest: HashMap<i64, usize> = HashMap::from([(0, 0)]); // running total -> latest count of values read
    let mut total = 0;
    let mut best: Option<usize> = None;
    for (i, &x) in nums.iter().enumerate() {
        let j = i + 1; // how many values have been read
        total += i64::from(x);
        // ask first: the nearest earlier place with the total we need
        if let Some(&start) = latest.get(&(total - target)) {
            let length = j - start;
            best = Some(best.map_or(length, |b| b.min(length)));
        }
        latest.insert(total, j); // then remember, overwriting: a later place gives a shorter stretch
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * 10^5 values of up to 10^9 add up to 10^14, so the total and the keys of the map are i64.
// * insert replaces the value of an existing key, which is wanted here. entry(total).or_insert(j) keeps the first
//   place: that is the version for the longest stretch.
// * None is smaller than every Some, so best.min(Some(length)) would stay None for ever. map_or handles the first
//   stretch that is found.
// * j - start cannot go below 0: every place in the map was stored in an earlier round.
// <<< HIDE
