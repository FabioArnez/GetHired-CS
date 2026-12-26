// alg55 · Clone a Graph
//
// Given by gym, in the part of `Node`: `pub struct GraphNode { pub val: i32, pub neighbors: Vec<Rc<RefCell<GraphNode>>> }`
// with `GraphNode::new(val)`.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
use std::collections::{HashMap, VecDeque};

// <<< HIDE
pub fn clone_graph(node: Option<Rc<RefCell<GraphNode>>>) -> Option<Rc<RefCell<GraphNode>>> {
    // >>> SOLUTION
    let start = node?;
    let copy_of = |n: &Rc<RefCell<GraphNode>>| Rc::new(RefCell::new(GraphNode::new(n.borrow().val)));
    // address of an original -> its copy. The copy exists before we explore from it, so cycles are safe.
    let mut copies = HashMap::from([(Rc::as_ptr(&start), copy_of(&start))]);
    let mut queue = VecDeque::from([start.clone()]);
    while let Some(cur) = queue.pop_front() {
        let copy = copies[&Rc::as_ptr(&cur)].clone();
        for nb in &cur.borrow().neighbors {
            let nb_copy = copies.entry(Rc::as_ptr(nb)).or_insert_with(|| {
                queue.push_back(nb.clone()); // the first time we meet nb: copy it and schedule it
                copy_of(nb)
            });
            copy.borrow_mut().neighbors.push(nb_copy.clone()); // the edge between the copies, in the same order
        }
    }
    copies.remove(&Rc::as_ptr(&start))
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time, O(V) extra space.
// * Rc::clone would only add an owner of the same node. A deep copy needs a new Rc::new(RefCell::new(..)) per node.
// * Rc::as_ptr gives the address: a cheap key that stands for identity. RefCell itself cannot be hashed.
// * borrow_mut on the copy while the original is borrowed is fine: they are different cells. Borrowing the same cell
//   mutably while it is borrowed panics at run time.
// * The copied graph has cycles of Rc, so it is never freed. Fine here; use indices or Weak in a real program.
// <<< HIDE
