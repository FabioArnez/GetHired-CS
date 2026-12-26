// ltwo03 · Pairs a Fixed Distance Apart, Each Once
//
// A pair of values `[x, y]` is a tuple `(x, y)` here.

pub fn pairs_apart(nums: &[i32], d: i32) -> Vec<(i32, i32)> {
    let mut out = Vec::new();
    let (mut i, mut j) = (0, 1); // both start on the left: i stands on the smaller value of a pair, j on the larger
    while j < nums.len() {
        let diff = nums[j] - nums[i]; // 1. look at the current pair
        if diff < d {
            // 2. too close together. Who leaves? The one whose difference can only get smaller with the
            //    partners that are left for it. Move its pointer one step to the right.
            // >>> SOLUTION
            j += 1; // every i still to come is at least as large, so nums[j] can never be d away
            // <<< SOLUTION
        } else if diff > d {
            // 2. too far apart. Ask again: whose difference can only get larger from here on?
            // >>> SOLUTION
            i += 1; // every j still to come is at least as large, so nums[i] can never be d away
            // <<< SOLUTION
        } else {
            out.push((nums[i], nums[j])); // a match: report it, and both values leave
            i += 1;
            j += 1;
            // 3. skip equal neighbours: step past the copies of the value that j stood on a moment ago.
            // >>> SOLUTION
            while j < nums.len() && nums[j] == nums[j - 1] {
                j += 1;
            }
            // <<< SOLUTION
        }
    }
    out
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output. Both pointers only move to the right.
// * The test j < nums.len() must come first: && does not evaluate its right side when the left one is false. The other
//   order panics at the end of the list.
// * Two pointers are two positions here, not two references. Positions are plain numbers, so nothing is borrowed while
//   they move.
// * The three branches can be a match on diff.cmp(&d) with Less, Greater and Equal. Then the compiler checks that no
//   case is forgotten.
// <<< HIDE
