// alg32 · Merge Two Sorted Lists
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list.
use gym::*;

pub fn merge_two_lists(a: Option<Box<ListNode>>, b: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let (mut a, mut b) = (a, b);
    let mut dummy = ListNode::new(0); // stands before the real head: no special case for the first node
    let mut tail = &mut dummy; // last node of the merged list so far
    while let (Some(x), Some(y)) = (&a, &b) {
        let smaller = if x.val <= y.val { &mut a } else { &mut b }; // <= takes equal values from a first (stable)
        let mut node = smaller.take().unwrap(); // the pattern above has checked that both lists have a node
        *smaller = node.next.take(); // advances a or b
        tail = tail.next.insert(node);
    }
    tail.next = a.or(b); // the rest is already sorted: attach it whole
    dummy.next
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time, O(1) extra space.
// * A node has one owner, so splicing means: take it out of its list, give the list its rest, put the node behind the
//   tail. Forgetting the second step loses the rest of that list, but it can never create a cycle.
// * Option::insert stores a value and returns a &mut to it, which is exactly the new tail.
// * x and y borrow a and b only until the comparison is done. After that the compiler allows &mut a or &mut b.
// * a.or(b) keeps the first list that is not empty. At this point at most one of them is.
// * The recursive version is short in Rust (match on (a, b)), but it needs O(n + m) stack.
// <<< HIDE
