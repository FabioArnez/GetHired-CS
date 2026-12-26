// alg05 · Top K Frequent Elements

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn top_k_frequent(nums: &[i32], k: usize) -> Vec<i32> {
    // >>> SOLUTION
    let mut counts: HashMap<i32, usize> = HashMap::new();
    for &x in nums {
        *counts.entry(x).or_insert(0) += 1;
    }
    let mut buckets = vec![vec![]; nums.len() + 1]; // buckets[c]: the values that occur c times
    for (value, c) in counts {
        buckets[c].push(value);
    }
    // Most frequent first, and stop after k values.
    buckets.into_iter().rev().flatten().take(k).collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * or_insert returns a &mut to the counter, hence the * in front. The key is looked up only once.
// * Iterators are lazy: take(k) stops the sweep, nothing after the k-th value is visited.
// * Heap alternative, O(m log k) for m distinct values: BinaryHeap is a max-heap, so store Reverse((count, value))
//   and pop whenever it holds more than k entries.
// * select_nth_unstable_by_key on a Vec of pairs, with Reverse(count) as the key, puts the k most frequent in front
//   in O(m), without sorting them.
// * A HashMap has a different order in every run. Never let an answer depend on it; here any order is allowed.
// <<< HIDE
