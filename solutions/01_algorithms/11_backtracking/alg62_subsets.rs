// alg62 · Subsets

pub fn subsets(nums: &[i32]) -> Vec<Vec<i32>> {
    // >>> SOLUTION
    fn backtrack(rest: &[i32], path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        out.push(path.clone()); // every node of the recursion tree is a subset
        for (i, &x) in rest.iter().enumerate() {
            path.push(x); // choose x
            backtrack(&rest[i + 1..], path, out); // explore: only later elements, so no subset comes twice
            path.pop(); // un-choose, so the next round starts from the same path
        }
    }
    let mut out = Vec::new();
    backtrack(nums, &mut Vec::new(), &mut out);
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * 2^n) time, O(n) extra space besides the output.
// * A closure cannot call itself, so the recursion is an inner fn. It captures nothing: its state comes in as
//   parameters, and the signature shows what it may change.
// * Forgetting the clone does not compile: path is only borrowed, so it cannot be moved into out.
// * path and out are passed on without writing &mut again. The compiler lends them for the length of the call
//   (a reborrow), and afterwards they can be used again.
// * &rest[i + 1..] is a view, not a copy. For the last element it is the empty slice, not a panic.
// * Vec::with_capacity(1 << nums.len()) would save the regrowing of out.
// <<< HIDE
