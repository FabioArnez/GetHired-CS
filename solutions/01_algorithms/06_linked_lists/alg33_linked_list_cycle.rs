// alg33 · Linked List Cycle
//
// A `Box` has one owner, so it cannot form a cycle. The nodes here are shared:
// `pub struct SharedNode { pub val: i32, pub next: Option<Rc<RefCell<SharedNode>>> }`
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn has_cycle(head: Option<Rc<RefCell<SharedNode>>>) -> bool {
    // >>> SOLUTION
    let next = |node: Option<Rc<RefCell<SharedNode>>>| node.and_then(|n| n.borrow().next.clone());
    let mut slow = head.clone();
    let mut fast = next(next(head));
    while let (Some(a), Some(b)) = (&slow, &fast) {
        if Rc::ptr_eq(a, b) {
            return true; // the same node, not just the same value
        }
        slow = next(slow);
        fast = next(next(fast));
    }
    false // fast fell off the end
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Rc::ptr_eq compares identity. == would compare the contents, and on a cycle it would never end.
// * Cloning an Rc copies a pointer and counts one more owner. and_then goes on only if there is a node.
// * fast starts two steps ahead, so that the first comparison is not head with itself.
// * A cycle of Rc is never freed: each node keeps the next one alive. Weak pointers for the back links avoid that.
// <<< HIDE
