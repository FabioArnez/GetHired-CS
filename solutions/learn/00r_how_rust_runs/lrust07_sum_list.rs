// lrust07 · Sum of a Linked List
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }`.
use gym::*;

pub fn list_total(head: Option<Box<ListNode>>) -> i64 {
    let mut total = 0i64; // the values fit in an i32, their sum does not
    let mut cur = &head;
    // >>> SOLUTION
    while let Some(node) = cur {
        total += i64::from(node.val);
        cur = &node.next;
    }
    // <<< SOLUTION
    total
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * cur is a reference that moves along the list. Nothing is moved out of the nodes and nothing is copied.
// * i64::from(x) converts without loss. With `total: i32` the additions would overflow, and the program would panic.
// * A recursion over 10^5 nodes may fill the stack. Even freeing such a list is recursive by default: gym's ListNode
//   has a loop for that.
// <<< HIDE
