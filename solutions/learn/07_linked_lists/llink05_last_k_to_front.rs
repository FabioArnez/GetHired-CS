// llink05 · Move the Last k Nodes to the Front
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }`. Safe Rust allows no second
// reference into a list while a `&mut` into it is in use. So `back` is a number here: the position of the node that
// `back` stands on in the lesson (the head has position 0). A second walk to that node is fine, and it is given.
use gym::*;

pub fn last_k_to_front(head: Option<Box<ListNode>>, k: usize) -> Option<Box<ListNode>> {
    let mut front = head.as_ref().unwrap(); // 1 <= k < n, so there are at least two nodes
    for _ in 0..k {
        front = front.next.as_ref().unwrap(); // 1. open the gap: front is k nodes ahead of the head
    }
    let mut back = 0;
    // 2. move both together until front is ON the last node
    while let Some(after) = &front.next {
        // >>> SOLUTION
        front = after;
        back += 1;
        // <<< SOLUTION
    }
    // 3. back is now the position of the node before the last k nodes. `link` becomes the link behind that node.
    let mut head = head;
    let mut link = &mut head;
    for _ in 0..=back {
        link = &mut link.as_mut().unwrap().next;
    }
    //    Take the last k nodes out of `link`, which also cuts the list there. Walk to the end of what you took, and
    //    tie the old head to that end.
    // >>> SOLUTION
    let mut new_head = link.take(); // back becomes the last node of the first part
    let mut end = &mut new_head;
    while let Some(node) = end {
        end = &mut node.next;
    }
    *end = head; // the old last node now leads to the old first node
    // === STUB
    // // TODO: your code here
    // let new_head: Option<Box<ListNode>> = todo!();
    // <<< SOLUTION
    new_head
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time: one walk with two positions, a second one to the cut and then to the end; O(1) extra space.
// * front is a shared reference. It is used for the last time in the loop, so after the loop the list may be moved
//   and changed again.
// * take() is the cut and the saved name in one step: the link becomes None, and the k nodes belong to new_head. The
//   order cannot go wrong as it can with raw pointers.
// * The last walk compiles because every round gives `end` a new value. With a `break` or a condition inside the
//   loop, the borrow checker refuses to use `end` afterwards (E0499), and you test with is_some() and step with
//   as_mut().
// * A real single pass needs a raw pointer to the last node and unsafe code. In an interview, say so and take the
//   second walk: it is still O(n).
// * On a slice this is rotate_right(k).
// <<< HIDE
