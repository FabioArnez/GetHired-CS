// alg85 · Reorder a Linked List
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list. Relink the nodes behind the `&mut`; nothing is returned.
use gym::*;

pub fn reorder(head: &mut Option<Box<ListNode>>) {
    // >>> SOLUTION
    let mut len = 0;
    let mut node = &*head;
    while let Some(x) = node {
        len += 1;
        node = &x.next;
    }

    // 1. Cut after the first half, which is never shorter than the second.
    let mut link = &mut *head;
    for _ in 0..len - len / 2 {
        link = &mut link.as_mut().unwrap().next; // there are len nodes, so this one exists
    }
    let mut rest = link.take();

    // 2. Reverse the second half.
    let mut second = None;
    while let Some(mut node) = rest {
        rest = node.next.take();
        node.next = second;
        second = Some(node);
    }

    // 3. Put the nodes of the second half between those of the first.
    let mut link = head; // the link to the next node of the first half
    while let Some(mut node) = second {
        second = node.next.take();
        let first = link.as_mut().unwrap(); // the first half is at least as long as the second
        node.next = first.next.take();
        link = &mut first.next.insert(node).next;
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Slow and fast pointers work with shared references, but then the list cannot be cut at slow: that needs a &mut, and
//   no other reference may exist at the same time. Counting first is the simple way out.
// * link.take() is the cut. It cannot be forgotten: without it there is no second half to work with, and a list of
//   Boxes cannot contain a cycle.
// * &mut *head borrows the list for a while without giving the parameter away, so `head` can be used again in step 3.
// * With &mut Option<Box<..>> the caller keeps the list. Taking the Option by value would force you to return it.
// * The version with O(n) memory: move the boxes into a VecDeque, then pop from the front and the back in turn.
// <<< HIDE
