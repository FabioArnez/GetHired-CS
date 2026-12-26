// lhash05 · How Many Negatives in Each Range
//
// A question is a pair of positions `(lo, hi)` of the type `usize`.

pub fn negatives_in_ranges(nums: &[i32], questions: &[(usize, usize)]) -> Vec<i32> {
    // 1. build the table once: prefix[k] = how many of the first k values are negative
    let mut prefix = vec![0]; // none of the first 0 values is negative
    for &x in nums {
        // add the next entry: the previous entry, plus 1 if x is negative
        // >>> SOLUTION
        let last = prefix[prefix.len() - 1];
        prefix.push(if x < 0 { last + 1 } else { last });
        // <<< SOLUTION
    }

    // 2. subtract two entries: one subtraction answers one question
    let mut answers: Vec<i32> = Vec::new();
    for &(lo, hi) in questions {
        // append the count for positions lo..hi, both included
        // >>> SOLUTION
        answers.push(prefix[hi + 1] - prefix[lo]);
        // <<< SOLUTION
    }
    answers
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build the table, O(1) per question, O(n) extra space.
// * There is no index -1 for the last element. prefix.len() - 1 is safe here, because the table is never empty.
//   prefix.last() returns an Option with a reference: *prefix.last().unwrap().
// * i32::from(x < 0) turns a bool into 1 or 0: prefix.push(last + i32::from(x < 0)).
// * prefix[lo - 1] with lo = 0 panics: a usize cannot go below 0. The leading 0 makes that index unnecessary.
// <<< HIDE
