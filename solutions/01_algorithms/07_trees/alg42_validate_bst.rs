// alg42 · Validate a Binary Search Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// Values use the whole range of `i32`, including `i32::MIN` and `i32::MAX`.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
/// True if every value of the subtree lies strictly between lo and hi (None: no bound), and the subtree is a BST.
fn inside(tree: &Option<Rc<RefCell<TreeNode>>>, lo: Option<i32>, hi: Option<i32>) -> bool {
    let Some(node) = tree else { return true };
    let node = node.borrow();
    lo.is_none_or(|lo| lo < node.val)
        && hi.is_none_or(|hi| node.val < hi)
        && inside(&node.left, lo, Some(node.val))
        && inside(&node.right, Some(node.val), hi)
}

// <<< HIDE
pub fn is_valid_bst(root: Option<Rc<RefCell<TreeNode>>>) -> bool {
    // >>> SOLUTION
    inside(&root, None, None)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * Option<i32> says "no bound" without a special number, so i32::MIN and i32::MAX are ordinary values.
// * is_none_or(f) is true for None, otherwise it asks f. On older compilers: lo.map_or(true, |lo| lo < node.val).
// * borrow() returns a guard; the subtree functions borrow other nodes, so several guards can exist at once.
// <<< HIDE
