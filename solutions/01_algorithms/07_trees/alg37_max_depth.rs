// alg37 · Maximum Depth of a Binary Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn max_depth(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
    // >>> SOLUTION
    let Some(node) = root else { return 0 }; // base case: an empty subtree contributes no nodes
    let node = node.borrow();
    1 + max_depth(node.left.clone()).max(max_depth(node.right.clone())) // this node + the deeper side
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * node.left.clone() clones an Option<Rc<..>>: it copies a pointer and adds one to a counter, not the whole subtree.
// * A helper that takes &Option<Rc<RefCell<TreeNode>>> needs no clones at all. Mention it, or write it (see alg42).
// * borrow() checks at run time that nobody is changing the node, and returns a guard. Several readers are allowed.
// * a.max(b) on integers is a method. f64 has its own max, because floats are not Ord.
// * A tree that nobody shares is better written as Option<Box<TreeNode>>: no counters and no run-time checks.
// <<< HIDE
