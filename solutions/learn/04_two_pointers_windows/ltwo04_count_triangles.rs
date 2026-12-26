// ltwo04 · Count the Triangles

pub fn count_triangles(lengths: &[i32]) -> i32 {
    // >>> SOLUTION
    let mut a = lengths.to_vec(); // a copy to sort: the slice is only borrowed
    a.sort_unstable();
    let mut count = 0;
    for k in (2..a.len()).rev() {
        // fix one: the longest of the three
        let (mut lo, mut hi) = (0, k - 1); // two pointers on the rest, the stretch to its left
        while lo < hi {
            if a[lo] + a[hi] > a[k] {
                // a[lo] is the shortest partner of a[hi]. If these two beat a[k], so does a[hi] with
                // every position from lo to hi - 1: hi - lo triangles, and hi is finished.
                count += (hi - lo) as i32;
                hi -= 1;
            } else {
                lo += 1; // too short even with its longest partner a[hi]: lo is finished
            }
        }
    }
    count
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) for the sort plus O(n^2) for the walks: O(n^2). O(n) extra space for the copy.
// * (2..a.len()).rev() counts down without going below 0, and it is empty for fewer than three sticks. A while loop
//   with k -= 1 needs more care with a usize.
// * sort_unstable sorts in place without extra memory. Equal numbers cannot be told apart, so a stable sort gains
//   nothing.
// * With n = 2000 there are at most 1,331,334,000 triples, which just fits in an i32. From n = 2346 on, use i64.
// <<< HIDE
