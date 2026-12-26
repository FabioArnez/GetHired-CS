// llink01 · Count the Drops
//
// Given by gym: `pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }`. `None` is the empty list.
// The function borrows the list, so it can only read it. `cur` is a reference to a link, not to a node.
use gym::*;

pub fn count_drops(head: &Option<Box<ListNode>>) -> i32 {
    let mut drops = 0;
    let mut cur = head; // 1. start at the head
    // 2. stop when cur has no node after it to compare with
    while let Some(node) = cur
        && let Some(after) = &node.next
    {
        // 3. use the node: if the node after cur holds a smaller value than cur, count one drop.
        // >>> SOLUTION
        if after.val < node.val {
            drops += 1;
        }
        // <<< SOLUTION
        // 4. step along the link.
        // >>> SOLUTION
        cur = &node.next;
        // <<< SOLUTION
    }
    drops
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The pattern does the work of `cur is not None`: inside the loop, node and after are nodes for certain. There is
//   no way to read the val of a missing node.
// * `while let .. && let ..` needs the 2024 edition. Before that, write `while let Some(node) = cur` and an `if let`
//   for node.next inside.
// * node.next without the & would try to move the rest of the list out of a borrowed node: error E0507.
// * Idiomatic signatures take Option<&ListNode> instead of &Option<Box<ListNode>>. The step is then cur =
//   node.next.as_deref().
// <<< HIDE
