// lrust08 · Drop the First Nodes
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }`.
use gym::*;

pub fn drop_first(mut head: Option<Box<ListNode>>, k: usize) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    for _ in 0..k {
        head = head?.next; // the first node is freed here; an empty list ends the function with None
    }
    head
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(min(n, k)) time, O(1) extra space.
// * head? takes the box out of the Option, or returns None from the function when there is none.
// * .next moves the rest out of the node. The node itself is dropped at the end of the line: no memory leaks.
// * The same with match: match head { Some(node) => head = node.next, None => return None }.
// * `mut head` in the parameter list belongs to the function, not to its type: the caller does not see it.
// <<< HIDE
