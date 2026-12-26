// alg34 · Remove the N-th Node From the End
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list. Two passes are fine here: safe Rust allows no second reference into a list while a `&mut`
// into it is in use.
use gym::*;

pub fn remove_nth_from_end(head: Option<Box<ListNode>>, n: usize) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let mut len = 0;
    let mut node = &head;
    while let Some(x) = node {
        len += 1;
        node = &x.next;
    }

    let mut head = head;
    let mut link = &mut head; // the link that leads to the current node: `head` itself or some `next`
    for _ in 0..len - n {
        link = &mut link.as_mut().unwrap().next; // there are len nodes, so this one exists
    }
    *link = link.take().and_then(|removed| removed.next); // the link skips the node, which is freed here
    head
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(L) time in two passes, O(1) space.
// * Walking over links (&mut Option<Box<..>>) instead of nodes makes a dummy node unnecessary: head is a link like any
//   other, so removing the first node is not a special case.
// * take() leaves None in the link and gives you the node. Moving out of *link directly is an error, because a
//   reference must always point to a valid value.
// * The removed Box is dropped at the end of the closure, after its next has been moved out: only one node is freed.
// * One pass: a recursive function that returns the distance to the end and removes the node on the way back (O(L)
//   stack), or a leading pointer obtained with unsafe. In an interview, offer the two passes and explain why.
// <<< HIDE
