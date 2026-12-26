// llink03 · Swap Neighbours in Pairs
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list. `first` and `second` are taken out of the list, so you own both boxes. A box can be in
// one place only: after `Some(first)` has gone into a link, the name `first` cannot be used any more.
use gym::*;

pub fn swap_pairs(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    let mut dummy = ListNode::new(0); // 1. put a dummy in front: the first pair is then a pair like any other
    dummy.next = head;
    let mut prev = &mut dummy; // 2. stand one node early: prev is the node before the pair
    // is there a whole pair behind prev?
    while prev.next.as_ref().is_some_and(|first| first.next.is_some()) {
        let mut first = prev.next.take().unwrap(); // the test of the loop has seen both nodes
        let mut second = first.next.take().unwrap();
        // 3. rewire: prev -> first -> second -> rest   must become   prev -> second -> first -> rest.
        //    Three links change. Choose an order in which the rest of the list is never cut off.
        // >>> SOLUTION
        first.next = second.next.take(); // save the rest: it now hangs behind `first`
        second.next = Some(first);
        prev.next = Some(second);
        // <<< SOLUTION
        // ... then step: move prev onto the node that now stands before the next pair.
        // >>> SOLUTION
        prev = prev.next.as_mut().unwrap().next.as_mut().unwrap(); // the two nodes linked in just now
        // <<< SOLUTION
    }
    dummy.next // 4. the first real node, whichever it is now
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * In the wrong order (second.next = Some(first) first) the compiler stops you: first has been moved, and first.next
//   = .. is error E0382. A lost rest or a cycle cannot be built from boxes by accident.
// * `prev = first` is impossible for the same reason: first now belongs to second.next. The way to it leads through
//   the list, as in the step above.
// * take() leaves None behind, so prev, first and second are complete nodes at every moment.
// * The unwraps cannot fail: the loop has checked both nodes, and the step reads links that were set two lines
//   before.
// <<< HIDE
