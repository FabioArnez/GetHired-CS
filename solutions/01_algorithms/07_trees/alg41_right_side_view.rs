// alg41 · Right Side View
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn right_side_view(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
    // >>> SOLUTION
    let mut view = Vec::new();
    let mut queue = VecDeque::from_iter(root); // empty if there is no root
    while let Some(last) = queue.back() {
        view.push(last.borrow().val); // the queue holds one full level, from left to right
        for _ in 0..queue.len() { // replace it by the next level
            let node = queue.pop_front().unwrap(); // the loop runs once per node of the level
            let node = node.borrow();
            queue.extend(node.left.clone());
            queue.extend(node.right.clone());
        }
    }
    view
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(w) extra space for the widest level.
// * while let with back() does two jobs: it ends the loop on an empty queue and gives the right-most node of the level.
// * `last` borrows the queue. The borrow ends after the push into view, so the queue can be changed in the inner loop.
// * extend accepts an Option, because an Option is an iterator over zero or one items.
// * The DFS version is an inner fn (tree: &Option<Rc<..>>, depth: usize, view: &mut Vec<i32>) that visits the right
//   child first and pushes when depth == view.len(). It needs O(h) stack and clones nothing.
// <<< HIDE
