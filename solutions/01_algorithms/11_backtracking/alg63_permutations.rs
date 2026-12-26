// alg63 · Permutations

pub fn permutations(nums: &[i32]) -> Vec<Vec<i32>> {
    // >>> SOLUTION
    // used[i]: nums[i] is already somewhere in path
    fn backtrack(nums: &[i32], used: &mut [bool], path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if path.len() == nums.len() {
            out.push(path.clone()); // a leaf: every position is filled
            return;
        }
        for (i, &x) in nums.iter().enumerate() {
            if used[i] {
                continue;
            }
            used[i] = true; // choose
            path.push(x);
            backtrack(nums, used, path, out); // explore
            path.pop(); // un-choose: undo both pieces of state
            used[i] = false;
        }
    }
    let mut out = Vec::new();
    backtrack(nums, &mut vec![false; nums.len()], &mut Vec::new(), &mut out);
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * n!) time, O(n) extra space besides the output.
// * The loop must not borrow what the recursion changes. Going over nums is fine; `for u in used.iter_mut()` would
//   keep used borrowed, and the recursive call would not compile. Hence the index.
// * used is a &mut [bool], not a &mut Vec<bool>: the function changes elements, never the length.
// * With many parameters, a struct that holds used, path and out, with backtrack as a method, reads better.
// * Swapping in one array needs only a &mut [i32] and a position: a.swap(k, i), recurse, a.swap(k, i) again.
// * The standard library has no permutations. The crate itertools has.
// <<< HIDE
