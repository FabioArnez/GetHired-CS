// alg40 · Level-Order Traversal
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. `VecDeque` plays the part of `collections.deque`; `Vec::remove(0)` is O(n) per call.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn level_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
    // >>> SOLUTION
    let mut levels = Vec::new();
    let mut queue = VecDeque::from_iter(root); // empty if there is no root
    while !queue.is_empty() {
        let mut level = Vec::with_capacity(queue.len());
        for _ in 0..queue.len() { // the queue holds exactly one level at this point
            let node = queue.pop_front().unwrap(); // the loop runs once per node of the level
            let node = node.borrow();
            level.push(node.val);
            queue.extend(node.left.clone());
            queue.extend(node.right.clone());
        }
        levels.push(level);
    }
    levels
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(w) extra space for the widest level.
// * The range 0..queue.len() is built once, before the first round, so the nodes added inside do not change it.
// * An Option is an iterator over zero or one items. That is why from_iter and extend accept it: no `if let` for a
//   missing child. The longer form is fine too: if let Some(left) = &node.left { queue.push_back(left.clone()) }.
// * Cloning an Rc copies a pointer. The queue then shares the node with the tree, which is what Rc is for.
// * A Vec popped from the back would be a stack, which gives a DFS instead of a BFS.
// <<< HIDE
