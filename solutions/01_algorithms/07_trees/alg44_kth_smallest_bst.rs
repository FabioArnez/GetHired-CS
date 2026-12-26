// alg44 · k-th Smallest Element in a BST
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// Rust has no recursion limit like Python: recursion that is too deep ends the program. Use an explicit stack.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn kth_smallest(root: Option<Rc<RefCell<TreeNode>>>, k: usize) -> i32 {
    // >>> SOLUTION
    let mut path = Vec::new(); // nodes whose left side is being visited; their own value is still to come
    let mut tree = root;
    let mut to_skip = k - 1;
    loop {
        while let Some(node) = tree {
            tree = node.borrow().left.clone(); // as far left as possible
            path.push(node);
        }
        let node = path.pop().unwrap(); // the next value in sorted order; it exists because k <= number of nodes
        if to_skip == 0 {
            return node.borrow().val;
        }
        to_skip -= 1;
        tree = node.borrow().right.clone();
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(h + k) time, O(h) extra space.
// * A Vec is the stack: push and pop at the end. There is no separate stack type.
// * The stack keeps Rc clones, not references: a reference into a node would depend on the guard returned by borrow(),
//   and the guard would have to live as long as the reference.
// * The order of the two lines in the inner loop matters: push moves node, so its left child is read before that.
// * With Option<Box<TreeNode>> trees the stack could hold plain &TreeNode, with no counters and no guards.
// * An iterator is the reusable form: a struct with the stack, and next() doing one round. Then bst.nth(k - 1).
// <<< HIDE
