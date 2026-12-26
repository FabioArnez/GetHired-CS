// ltree04 · The Deepest Node, Leftmost First
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`. `None`
// is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement. The
// tree is not empty, so `root` is always `Some`. `VecDeque` plays the part of `collections.deque`; `Vec::remove(0)`
// is O(n) per call.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn deepest_leftmost(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
    // >>> SOLUTION
    let root = root.unwrap(); // the problem promises a tree that is not empty
    let mut best = (root.borrow().val, 0); // (value, depth)
    let mut queue = VecDeque::from([(root, 0)]);
    while let Some((node, depth)) = queue.pop_front() {
        let node = node.borrow();
        if depth > best.1 {
            best = (node.val, depth); // the first node to come out at a new depth is the leftmost one of that level
        }
        for child in [&node.left, &node.right].into_iter().flatten() {
            queue.push_back((child.clone(), depth + 1));
        }
    }
    best.0
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(width) space for the queue.
// * [&node.left, &node.right].into_iter().flatten() skips the missing children: an Option is an iterator over zero or
//   one items. Two if let blocks, one per child, do the same.
// * root.borrow().val copies an i32 out of the node, and the borrow ends with that line. So root can move into the
//   queue in the next line.
// * A Vec<Rc<..>> per level works without a queue: build the next level from the current one, and keep the first value
//   whenever the new level is not empty.
// * unwrap is fine where the problem rules out None. Say so in a comment, or use expect("the tree is not empty").
// <<< HIDE
