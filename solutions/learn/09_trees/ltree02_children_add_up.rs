// ltree02 · Every Parent Is the Sum of Its Children
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn children_add_up(root: Option<Rc<RefCell<TreeNode>>>) -> bool {
    // >>> SOLUTION
    let Some(node) = root else { return true }; // 1. empty tree: nothing in it breaks the rule
    let node = node.borrow();
    if node.left.is_none() && node.right.is_none() {
        return true; // a leaf has no children to add up
    }
    // The value of a child, or 0 when there is no child.
    let value = |child: &Option<Rc<RefCell<TreeNode>>>| child.as_ref().map_or(0, |c| c.borrow().val);
    // 2. ask both subtrees, 3. combine: this node is right and so is everything below it
    node.val == value(&node.left) + value(&node.right)
        && children_add_up(node.left.clone())
        && children_add_up(node.right.clone())
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls. && stops at the first false.
// * as_ref turns &Option<Rc<..>> into Option<&Rc<..>>: you look at the child and leave it in the tree. Without it,
//   map_or would have to take the child out of a node that is only borrowed, and that does not compile.
// * map_or(0, ..) gives the missing child a value. The type forces that decision: a missing child cannot be read by
//   mistake, as it can through a null pointer.
// * The node stays borrowed while its children are asked. That is fine: any number of borrow() may be open at a time,
//   and nobody calls borrow_mut().
// <<< HIDE
