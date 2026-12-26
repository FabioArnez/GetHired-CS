// alg31 · Reverse a Linked List
//
// Given by gym: pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }
// Reuse the nodes; do not allocate new ones. None is the empty list.
use gym::*;

pub fn reverse_list(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let mut rest = head;
    let mut prev = None; // head of the part already reversed
    while let Some(mut node) = rest {
        rest = node.next.take(); // save the way forward, and leave None behind
        node.next = prev;
        prev = Some(node);
    }
    prev // the old tail
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Every node has exactly one owner, so reversing means moving boxes: take() moves the tail out and leaves None.
// * node.next = prev moves prev away, and the next line gives it a new value: the compiler checks that.
// * Dropping a very long list is recursive (one Box drops the next) and can overflow the stack; production lists
//   write their own Drop with a loop.
// <<< HIDE
