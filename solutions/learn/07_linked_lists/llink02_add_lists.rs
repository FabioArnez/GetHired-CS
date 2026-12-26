// llink02 · Add Two Lists, Node by Node
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list. Both lists are borrowed: read them, and make new boxes for the result. All sums fit in an
// `i32`.
use gym::*;

pub fn add_lists(a: &Option<Box<ListNode>>, b: &Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let (mut cur_a, mut cur_b) = (a, b);
    let mut head = None; // the result list
    let mut end = &mut head; // the empty link at its end, so that adding at the back needs no walk
    while cur_a.is_some() || cur_b.is_some() {
        let mut value = 0;
        if let Some(node) = cur_a {
            value += node.val;
            cur_a = &node.next;
        }
        if let Some(node) = cur_b {
            value += node.val;
            cur_b = &node.next;
        }
        end = &mut end.insert(Box::new(ListNode::new(value))).next;
    }
    head
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time; the result takes O(max(n, m)) nodes, and the walk itself O(1) extra space.
// * A `tail` that points to the last node and a `head` that owns the first one are two ways into the same list. Rust
//   allows that only because `end` is a &mut borrowed from head, and head is not used until `end` is done.
// * Because `end` points to a link and not to a node, the first node is no special case: at the start the empty link
//   is head itself.
// * Option::insert puts the value in and returns a &mut to it. `*end = Some(..)` followed by
//   `end = &mut end.as_mut().unwrap().next` does the same in two steps.
// * `node` in the two `if let` lines is a reference to a box, and reading node.val copies an i32. Nothing is cloned.
// <<< HIDE
