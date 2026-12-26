// ltree01 · Nodes With Exactly One Child
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn one_child_nodes(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
    // 1. empty tree: what is the answer for None?
    let Some(node) = root else {
        // >>> SOLUTION
        return 0;
        // <<< SOLUTION
    };
    let node = node.borrow();
    // 2. ask both subtrees
    let left = one_child_nodes(node.left.clone());
    let right = one_child_nodes(node.right.clone());
    // 3. combine with the node itself: add 1 if this node has exactly one child.
    // >>> SOLUTION
    let here = if node.left.is_none() != node.right.is_none() { 1 } else { 0 };
    left + right + here
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * is_none looks at the link and does not borrow the child, so no node is opened just to see whether it is there.
// * node.left.clone() copies a pointer and adds one to the counter of owners. The subtree itself is not copied.
// * Comparing the children with node.left != node.right would compare whole subtrees, value by value. It is wrong
//   here, and slow: O(n) for one node.
// * let ... else must leave the function in its else part. After it, node is a plain Rc and not an Option.
// * i32::from(a != b) turns a bool into 0 or 1.
// <<< HIDE
