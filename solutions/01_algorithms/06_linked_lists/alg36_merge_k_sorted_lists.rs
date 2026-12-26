// alg36 · Merge k Sorted Lists
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }` with `ListNode::new(val)`.
// `None` is the empty list. `ListNode` implements `Eq` but not `Ord`, so nodes cannot be ordered directly.
use gym::*;

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn merge_k_lists(lists: Vec<Option<Box<ListNode>>>) -> Option<Box<ListNode>> {
    // >>> SOLUTION
    let mut lists = lists; // lists[i] is what is left of list i
    // The heap holds (value of the first node, i). The nodes stay in `lists`, so they never have to be compared.
    let mut heads: BinaryHeap<_> =
        lists.iter().enumerate().filter_map(|(i, list)| list.as_ref().map(|node| Reverse((node.val, i)))).collect();

    let mut dummy = ListNode::new(0);
    let mut tail = &mut dummy;
    while let Some(Reverse((_, i))) = heads.pop() {
        let mut node = lists[i].take().unwrap(); // an entry (_, i) exists only while list i has a node
        lists[i] = node.next.take();
        if let Some(next) = &lists[i] {
            heads.push(Reverse((next.val, i))); // the successor takes its place
        }
        tail = tail.next.insert(node);
    }
    dummy.next
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(N log k) time, O(k) extra space.
// * BinaryHeap is a max-heap. Reverse turns the order around, which is clearer than negating values (and -i32::MIN
//   overflows).
// * Tuples compare element by element, so equal values are ordered by i. This also makes the merge stable.
// * To put the nodes themselves into the heap, wrap them in your own struct and implement Ord for it: four traits
//   (PartialEq, Eq, PartialOrd, Ord). Indices into `lists` are shorter.
// * lists[i].take() is necessary: a node cannot be moved out of a Vec by indexing, it has to be replaced by something.
// * peek_mut changes the top entry in place: one repair of the heap instead of a pop and a push.
// <<< HIDE
