// alg45 · Vertical Order Traversal
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`.
// `None` is the empty tree. Tuples are compared element by element, as in Python.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn vertical_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
    // >>> SOLUTION
    let mut cells = Vec::new(); // (column, row, value): the required order is the order of these tuples
    let mut todo = vec![(root, 0, 0)];
    while let Some((tree, row, col)) = todo.pop() {
        let Some(node) = tree else { continue };
        let node = node.borrow();
        cells.push((col, row, node.val));
        todo.push((node.left.clone(), row + 1, col - 1));
        todo.push((node.right.clone(), row + 1, col + 1));
    }
    cells.sort_unstable();

    cells
        .chunk_by(|a, b| a.0 == b.0) // neighbours with the same column belong together
        .map(|column| column.iter().map(|&(_, _, val)| val).collect())
        .collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time, O(n) extra space.
// * sort_unstable is usually faster than sort and needs no extra memory. Equal tuples are identical, so nobody can see
//   whether the sort was stable.
// * chunk_by cuts a slice into runs of equal neighbours without copying. It only looks at neighbours: sort first.
// * For another order: sort_by_key(|&(col, row, val)| (col, Reverse(row), val)), with Reverse from std::cmp.
// * A BTreeMap<i32, Vec<(i32, i32)>> keeps the columns sorted, but the cells inside still have to be sorted. A HashMap
//   has no order, and its order even changes from run to run.
// * Column numbers can be negative, so they are i32. A usize would panic at the first step to the left.
// <<< HIDE
