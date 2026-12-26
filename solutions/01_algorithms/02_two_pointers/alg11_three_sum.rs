// alg11 · 3Sum
//
// The sum of three values fits in an `i32`. A triplet is an array, `[i32; 3]`.

pub fn three_sum(nums: &[i32]) -> Vec<[i32; 3]> {
    // >>> SOLUTION
    let mut a = nums.to_vec(); // a sorted copy
    a.sort_unstable();
    let mut out = Vec::new();
    for i in 0..a.len() {
        if a[i] > 0 {
            break; // the smallest of the three is positive: the sum cannot be 0
        }
        if i > 0 && a[i] == a[i - 1] {
            continue; // same first value as before: same triplets again
        }
        let (mut lo, mut hi) = (i + 1, a.len() - 1);
        while lo < hi {
            let sum = a[i] + a[lo] + a[hi];
            if sum < 0 {
                lo += 1;
            } else if sum > 0 {
                hi -= 1;
            } else {
                out.push([a[i], a[lo], a[hi]]);
                lo += 1;
                hi -= 1;
                while lo < hi && a[lo] == a[lo - 1] {
                    lo += 1; // skip copies of the second value
                }
            }
        }
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(n) for the sorted copy, plus the output.
// * `for i in 0..a.len() - 2` panics for fewer than two elements (or wraps around in a release build). Going up to
//   a.len() is harmless: the inner loop does not start. Inside the loop, a.len() is at least 1.
// * sort_unstable is usually faster than sort and allocates nothing. Equal numbers cannot be told apart, so a stable
//   order would bring nothing.
// * [i32; 3] is Copy and lives inside the outer Vec. A Vec<Vec<i32>> makes one allocation per triplet.
// * With nums: Vec<i32> the function would own the data and could sort it without a copy.
// <<< HIDE
