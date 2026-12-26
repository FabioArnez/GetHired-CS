// ltree07 · Nodes That Equal Everything Below Them
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
// Rust has no `nonlocal`: the record travels as `&mut i32`, and all the calls change the same variable.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

/// Returns the sum of all the values in the subtree.
fn total(tree: &Option<Rc<RefCell<TreeNode>>>, found: &mut i32) -> i32 {
    let Some(node) = tree else { return 0 }; // 1. empty tree
    let node = node.borrow();
    let left = total(&node.left, found); // 2. ask both subtrees
    let right = total(&node.right, found);
    // 3. record: if this node is equal to the sum of everything below it, count it in `found`.
    // >>> SOLUTION
    if node.val == left + right {
        *found += 1;
    }
    // <<< SOLUTION
    // 4. return what the parent needs.
    // >>> SOLUTION
    left + right + node.val
    // <<< SOLUTION
}

pub fn equal_to_sum_below(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
    let mut found = 0; // the record: how many nodes have passed the check so far
    total(&root, &mut found);
    found
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * *found += 1 changes the number behind the reference. found += 1 does not compile.
// * found is lent on to each of the two calls in turn. Nothing has to be written for that, and after a call the loan
//   comes back.
// * A closure that captures found cannot call itself, so the recursion is a function, and its record is a parameter.
// * Without &mut: return (sum, count) and add up the counts of both subtrees and of the node itself.
// <<< HIDE
