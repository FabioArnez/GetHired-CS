// alg39 · Diameter of a Binary Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn diameter(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
    // >>> SOLUTION
    /// Returns the height in nodes, and raises `best` to the longest path (in edges) that bends inside this subtree.
    fn height(tree: &Option<Rc<RefCell<TreeNode>>>, best: &mut i32) -> i32 {
        let Some(node) = tree else { return 0 };
        let node = node.borrow();
        let left = height(&node.left, best);
        let right = height(&node.right, best);
        *best = (*best).max(left + right); // the path that has its highest point at this node
        1 + left.max(right) // the parent can only continue one of the two sides
    }
    let mut best = 0;
    height(&root, &mut best);
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * A closure cannot call itself, so the recursion is a function. An inner fn sees no variables of the outer one:
//   whatever it needs, such as best, is an argument.
// * Passing `best` on to the two calls works because a &mut is lent again for each call, one after the other.
// * Returning (height, best) as a tuple avoids the &mut and is just as fast.
// * Going down with &Option<Rc<..>> needs no clone, so no reference counter is touched.
// <<< HIDE
