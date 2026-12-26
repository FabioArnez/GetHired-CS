// ltree06 · Sum of the Values in a Range
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
// The test on a large tree measures the time, because it cannot count what a compiled program reads.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn range_sum(root: Option<Rc<RefCell<TreeNode>>>, lo: i32, hi: i32) -> i32 {
    // >>> SOLUTION
    let Some(node) = root else { return 0 }; // empty tree
    let node = node.borrow();
    if node.val < lo {
        return range_sum(node.right.clone(), lo, hi); // the node and its whole left subtree lie below the range
    }
    if node.val > hi {
        return range_sum(node.left.clone(), lo, hi); // the node and its whole right subtree lie above the range
    }
    node.val + range_sum(node.left.clone(), lo, hi) + range_sum(node.right.clone(), lo, hi) // in the range: ask both
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(height + k) time for k values in the range, O(height) space.
// * An i32 is enough for the tests. 10^5 values of up to 10^9 add up to 10^14: ask for the limits, and return i64 if
//   the sum can be that large, with i64::from(node.val) in the addition.
// * With a BTreeSet<i32> the same sum is set.range(lo..=hi).sum(). Careful: range panics when lo > hi, while this
//   function returns 0.
// * The three cases also fit into a match on (node.val < lo, node.val > hi). Early returns are easier to read here.
// * The guard of borrow() is alive during the calls below. They borrow other nodes, so nothing collides.
// <<< HIDE
