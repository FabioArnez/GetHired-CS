// alg86 · Same Tree and Subtree of Another Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. `==` on two such trees already compares shape and values: write the comparison yourself.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn is_same_tree(p: Option<Rc<RefCell<TreeNode>>>, q: Option<Rc<RefCell<TreeNode>>>) -> bool {
    // >>> SOLUTION
    match (p, q) {
        (None, None) => true,
        (Some(p), Some(q)) => {
            let (p, q) = (p.borrow(), q.borrow());
            p.val == q.val
                && is_same_tree(p.left.clone(), q.left.clone())
                && is_same_tree(p.right.clone(), q.right.clone())
        }
        _ => false, // one of them ends here, the other goes on
    }
    // <<< SOLUTION
}

pub fn is_subtree(root: Option<Rc<RefCell<TreeNode>>>, sub: Option<Rc<RefCell<TreeNode>>>) -> bool {
    // >>> SOLUTION
    if sub.is_none() {
        return true; // the empty tree is a subtree of every tree
    }
    let Some(node) = &root else { return false };
    is_same_tree(root.clone(), sub.clone())
        || is_subtree(node.borrow().left.clone(), sub.clone())
        || is_subtree(node.borrow().right.clone(), sub)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: is_same_tree O(min(n, m)); is_subtree O(n * m) in the worst case; both need O(h) stack.
// * A match on the pair (p, q) shows all cases at once, and the compiler reports a case that is missing.
// * == works on whole trees because TreeNode derives PartialEq, and Option, Rc and RefCell pass the comparison on. Know
//   it, say it, and then write the recursion.
// * Use borrow, not borrow_mut: p and q may be the same tree, and two mutable borrows of one cell panic.
// * Every clone here copies a pointer and changes a counter. Helpers that take &Option<Rc<..>> avoid that.
// * O(n + m): turn both trees into Vec<Option<i32>> in pre-order, None for a missing child, and search with KMP.
//   windows(m).any(|w| w == sub) is the short version, but O(n * m).
// <<< HIDE
