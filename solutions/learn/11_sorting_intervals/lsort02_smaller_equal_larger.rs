// lsort02 · Smaller, Equal, Larger
//
// Change the slice you are given, and return the two boundaries as a tuple.

pub fn three_way(nums: &mut [i32], pivot: i32) -> (usize, usize) {
    // >>> SOLUTION
    let (mut lo, mut mid, mut hi) = (0, 0, nums.len());
    // nums[..lo] is smaller, nums[lo..mid] is equal, nums[mid..hi] is not looked at yet, nums[hi..] is larger
    while mid < hi {
        if nums[mid] < pivot {
            nums.swap(lo, mid); // the value that comes back is equal to the pivot,
            lo += 1; // or it is nums[mid] itself: either way it has been looked at
            mid += 1;
        } else if nums[mid] > pivot {
            hi -= 1;
            nums.swap(mid, hi); // the value that comes back is unknown: mid stays
        } else {
            mid += 1;
        }
    }
    (lo, mid)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * nums.swap(i, j) takes two positions. std::mem::swap(&mut nums[i], &mut nums[j]) does not compile: it would borrow
//   the slice mutably twice.
// * The three cases also fit into match nums[mid].cmp(&pivot) with Less, Equal and Greater. The compiler then checks
//   that no case is missing.
// * &mut [i32] is enough, since the length does not change. &mut Vec<i32> would also allow push and pop, and would
//   accept only a Vec.
// * hi is a usize and starts at the length. hi -= 1 cannot go below 0, because mid < hi holds at that place.
// <<< HIDE
