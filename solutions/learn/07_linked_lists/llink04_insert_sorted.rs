// llink04 · Insert Into a Sorted List
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list.
use gym::*;

pub fn insert_sorted(head: Option<Box<ListNode>>, x: i32) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let mut head = head;
    let mut link = &mut head; // the link in front of the place: `head` itself or the `next` of a node
    while link.as_ref().is_some_and(|node| node.val < x) {
        link = &mut link.as_mut().unwrap().next; // the test has seen this node: it must stay in front of x
    }
    let rest = link.take(); // everything from the place on
    *link = Some(Box::new(ListNode { val: x, next: rest }));
    head
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for the walk, O(1) for the insertion itself, O(1) extra space.
// * A &mut to a link takes the place of the dummy: `head` is a link like any other, so neither the front of the list
//   nor the empty list is a special case.
// * `while let Some(node) = link { if .. { link = &mut node.next } else { break } }` looks nicer, but the borrow
//   checker refuses to use link after such a loop (E0499). Testing with as_ref() and stepping with as_mut() is
//   accepted.
// * take() moves the rest out and leaves None, so the new node can own it. Nothing is copied.
// * Vec::insert at the position from partition_point finds the place in O(log n) and then moves O(n) values. For many
//   insertions a BTreeSet or a BTreeMap with counts does each one in O(log n).
// <<< HIDE
