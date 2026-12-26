// ltree03 · Sum of the Values at One Depth
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
// `VecDeque` plays the part of `collections.deque`: `push_back` adds at the back, `pop_front` takes from the front.
use gym::*;
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

pub fn sum_at_depth(root: Option<Rc<RefCell<TreeNode>>>, d: usize) -> i32 {
    let Some(root) = root else { return 0 };
    let mut total = 0;
    let mut queue = VecDeque::from([(root, 0)]); // 1. put the root in the queue, with its depth
    while !queue.is_empty() { // 4. repeat until the queue is empty
        // 2. take a (node, depth) pair from the front.
        // >>> SOLUTION
        let (node, depth) = queue.pop_front().unwrap(); // the loop has just seen that the queue is not empty
        // === STUB
        // // TODO: your code here
        // let (node, depth): (Rc<RefCell<TreeNode>>, usize) = todo!();
        // <<< SOLUTION
        let node = node.borrow();
        if depth == d {
            total += node.val; // handle the node
        }
        // 3. add the children that exist at the back, each with its own depth.
        // >>> SOLUTION
        if let Some(left) = &node.left {
            queue.push_back((left.clone(), depth + 1));
        }
        if let Some(right) = &node.right {
            queue.push_back((right.clone(), depth + 1));
        }
        // <<< SOLUTION
    }
    total
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(width) space for the queue.
// * while let Some((node, depth)) = queue.pop_front() puts "take" and "repeat until empty" into one line, with no
//   unwrap. That is how you would write it yourself.
// * The queue owns its nodes together with the tree: clone copies the Rc, not the node. A queue of references
//   &TreeNode does not work, because each reference would need its borrow() guard to stay alive.
// * let node = node.borrow() hides the first node behind the second one. The Rc lives on until the end of the round,
//   and the guard needs that.
// * Vec::remove(0) would move all the other items: O(n) for each node.
// <<< HIDE
