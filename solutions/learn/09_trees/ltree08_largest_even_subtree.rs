// ltree08 · The Largest All-Even Subtree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. The tests build the trees, so you do not need the Python helpers of the problem statement.
// The test on a long path measures the time, because it cannot count what a compiled program reads.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
/// The number of nodes in the subtree if all its values are even, and None otherwise.
fn even_size(tree: &Option<Rc<RefCell<TreeNode>>>, best: &mut usize) -> Option<usize> {
    let Some(node) = tree else { return Some(0) }; // 1. empty tree: no nodes, and nothing odd in it
    let node = node.borrow();
    let left = even_size(&node.left, best); // 2. ask both subtrees, whatever this node holds
    let right = even_size(&node.right, best);
    if node.val % 2 != 0 {
        return None; // an odd value spoils this subtree and every subtree above it
    }
    let size = left? + right? + 1; // ? returns None if something odd lies below
    *best = (*best).max(size); // 3. record
    Some(size) // 4. return what the parent needs
}

// <<< HIDE
pub fn largest_even_subtree(root: Option<Rc<RefCell<TreeNode>>>) -> usize {
    // >>> SOLUTION
    let mut best = 0; // the size of the largest all-even subtree seen so far
    even_size(&root, &mut best);
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * Option<usize> holds the two facts that the parent needs: "all even?" and "how many?". No marker such as -1 is
//   needed, and usize could not hold it.
// * The place of ? matters. even_size(&node.left, best)? would leave the function before the right subtree is asked,
//   and the best subtree may lie there. So both calls come first, and ? is used on their results.
// * -3 % 2 is -1 in Rust, not 1: test % 2 != 0.
// * Dropping the returned Option at the end is deliberate. The compiler warns only for types marked must_use, such as
//   Result.
// <<< HIDE
