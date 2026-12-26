// llink06 · Split a List Into Two Halves
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }`. `None` is the empty list.
// `head` is a `&mut` to the caller's list: cut it, and return the second half. A second walk to the cut is fine here:
// safe Rust allows no second reference into a list while a `&mut` into it is in use.
use gym::*;

pub fn split_in_half(head: &mut Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let mut fast = head.as_ref()?; // an empty list has no second half
    let mut first_half = 1; // `slow` as a number: how many nodes there are up to the slow one
    // fast jumps only if it lands on a node, so slow ends on the FIRST middle: the last node of the first half
    while let Some(after) = &fast.next
        && let Some(target) = &after.next
    {
        fast = target;
        first_half += 1;
    }

    let mut link = head; // walk to the link behind the first half
    for _ in 0..first_half {
        link = &mut link.as_mut().unwrap().next; // the list has at least first_half nodes
    }
    link.take() // cut: None stays in the link, and the rest is the second half
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time: one pass with fast, half a pass to the cut; O(1) extra space.
// * `?` on an Option returns None from the function at once, which is the rule for the empty list.
// * take() cuts and returns in one step. Forgetting the cut is impossible: a node cannot be in both halves.
// * fast is a shared reference and slow only a count. With slow as a &mut, the compiler would refuse fast, which
//   reads the same list.
// * One node: first_half is 1, and link is the None behind that node, so take() returns None and changes nothing.
// * This is the first step of merge sort on a list. For a Vec, split_off(n / 2) does the same job.
// <<< HIDE
