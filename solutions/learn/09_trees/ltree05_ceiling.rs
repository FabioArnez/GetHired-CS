// ltree05 · Ceiling in a Search Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
// The test on a large tree measures the time, because it cannot count what a compiled program reads.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn ceiling(root: Option<Rc<RefCell<TreeNode>>>, x: i32) -> Option<i32> {
    let mut best = None; // the best candidate so far
    let mut tree = root; // 1. start at the root
    while let Some(node) = tree { // 4. stop at None
        let node = node.borrow();
        if node.val >= x { // 2. compare
            // 3a. node.val is a candidate. Remember it, then go to the side where a better one could be.
            // >>> SOLUTION
            best = Some(node.val);
            tree = node.left.clone();
            // <<< SOLUTION
        } else {
            // 3b. node.val is too small. Go to the side that is not ruled out.
            // >>> SOLUTION
            tree = node.right.clone();
            // <<< SOLUTION
        }
    }
    best
}

// >>> HIDE
// Notes
// -----
// Complexity: O(height) time, O(1) space.
// * This is the first item of range(x..) on a BTreeSet: set.range(x..).next() gives the smallest value that is not
//   less than x, in O(log n).
// * while let Some(node) = tree moves the Rc out of tree, so each branch must give tree a new value. If you forget
//   it, the compiler reports a use of a moved value, where another language would loop for ever.
// * The walk holds an Rc and not a reference: &node.left lives only as long as the guard of borrow(), which ends with
//   the round. Each step down costs one clone, a pointer and a counter.
// * A tree of Option<Box<TreeNode>> could be walked with plain references: tree = &node.left, without clone or borrow.
// <<< HIDE
