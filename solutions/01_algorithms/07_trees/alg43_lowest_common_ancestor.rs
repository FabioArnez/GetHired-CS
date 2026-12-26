// alg43 · Lowest Common Ancestor
//
// Given by gym: TreeNode { val: i32, left, right }, with children of type Option<Rc<RefCell<TreeNode>>>.
// p and q are nodes of the tree: compare them with Rc::ptr_eq, not by value.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

type Tree = Option<Rc<RefCell<TreeNode>>>;

pub fn lowest_common_ancestor(
    root: Option<Rc<RefCell<TreeNode>>>,
    p: Option<Rc<RefCell<TreeNode>>>,
    q: Option<Rc<RefCell<TreeNode>>>,
) -> Option<Rc<RefCell<TreeNode>>> {
    // >>> SOLUTION
    fn dfs(tree: &Tree, p: &Rc<RefCell<TreeNode>>, q: &Rc<RefCell<TreeNode>>) -> Tree {
        let node = tree.as_ref()?;
        if Rc::ptr_eq(node, p) || Rc::ptr_eq(node, q) {
            return Some(node.clone());
        }
        let left = dfs(&node.borrow().left, p, q);
        let right = dfs(&node.borrow().right, p, q);
        if left.is_some() && right.is_some() {
            return Some(node.clone()); // p and q are on different sides: their paths split here
        }
        left.or(right) // pass up whatever was found (maybe None)
    }
    dfs(&root, &p?, &q?)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * == on two Rc compares what they point to (whole subtrees); Rc::ptr_eq compares identity.
// * clone on an Rc copies the pointer and adds one to a counter. It does not copy the tree.
// * Going down with &Tree avoids those counter updates; only the answer is cloned.
// * ? on an Option returns None at once when there is nothing: the empty-subtree case in one character.
// <<< HIDE
