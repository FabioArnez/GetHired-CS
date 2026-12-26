// alg38 · Invert a Binary Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn invert_tree(root: Option<Rc<RefCell<TreeNode>>>) -> Option<Rc<RefCell<TreeNode>>> {
    // >>> SOLUTION
    if let Some(node) = &root {
        let mut node = node.borrow_mut();
        let (left, right) = (node.left.take(), node.right.take());
        node.left = invert_tree(right);
        node.right = invert_tree(left);
    }
    root
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * take() moves the child out and leaves None, so no counter changes and nothing is cloned.
// * std::mem::swap(&mut node.left, &mut node.right) does not compile here: node is a RefMut guard, and each field
//   access borrows the whole guard. Reborrow first: let n = &mut *node; then the two fields count as separate.
// * The guard of a node lives during the calls for its children. That is safe because they borrow other cells. If one
//   node appeared twice in the tree, the second borrow_mut would panic.
// * if let Some(node) = &root only looks at root, so that root can still be returned at the end.
// <<< HIDE
