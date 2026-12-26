```rust
use std::collections::{HashMap, HashSet};

// 1. Seen-set: stop at the first repeat
pub fn has_repeat(nums: &[i32]) -> bool {
    let mut seen = HashSet::new();
    nums.iter().any(|x| !seen.insert(x))       // insert is false when x was there; any stops at the first true
}


// 2. Complement map: "does an earlier element complete this one?"   (alg01)
pub fn two_sum(nums: &[i32], target: i32) -> Vec<usize> {
    let mut index_of = HashMap::new();
    for (j, &x) in nums.iter().enumerate() {
        if let Some(&i) = index_of.get(&(target - x)) {  // look up BEFORE inserting: never pair x with itself
            return vec![i, j];
        }
        index_of.insert(x, j);
    }
    vec![]
}


// 3. Counting
pub fn count_values(nums: &[i32]) -> HashMap<i32, usize> {
    let mut counts = HashMap::new();
    for &x in nums {
        *counts.entry(x).or_insert(0) += 1;    // letters: [0; 26] and (ch as u8 - b'a') as usize
    }
    counts
}


// 4. Group by a canonical key                                        (alg04)
pub fn group_anagrams(words: &[String]) -> Vec<Vec<String>> {
    let mut groups: HashMap<Vec<u8>, Vec<String>> = HashMap::new();
    for w in words {
        let mut key = w.as_bytes().to_vec();
        key.sort_unstable();                   // a Vec can be a key: it is hashed by its contents
        groups.entry(key).or_default().push(w.clone());
    }
    groups.into_values().collect()
}


// 5. Prefix sums + counts of earlier prefixes                        (alg08)
pub fn count_subarrays_with_sum(nums: &[i32], k: i64) -> usize {
    let mut seen = HashMap::from([(0i64, 1)]); // the empty prefix
    let (mut total, mut count) = (0, 0);
    for &x in nums {
        total += x as i64;
        count += seen.get(&(total - k)).copied().unwrap_or(0);  // earlier prefixes P with total - P == k
        *seen.entry(total).or_insert(0) += 1;
    }
    count
}


// 6. Bucket by count (counts are integers in 1..=n)                 (alg05)
pub fn values_by_count(nums: &[i32]) -> Vec<Vec<i32>> {
    let mut buckets = vec![vec![]; nums.len() + 1];
    for (value, c) in count_values(nums) {
        buckets[c].push(value);
    }
    buckets
}
```
