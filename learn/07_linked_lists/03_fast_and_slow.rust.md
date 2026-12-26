## In Rust

Two shared references into the same list are allowed, as long as you only read. So the search for the middle looks as
in Python.

```rust run like=trace1
use gym::*;

fn middle_value(head: &ListNode) -> i32 {
    let mut slow = head;                              // 1. start both at the head
    let mut fast = Some(head);
    while let Some(node) = fast                       // 2. check that fast can jump
        && let Some(after) = &node.next
    {
        slow = slow.next.as_deref().unwrap();         // 3. slow one link ...
        fast = after.next.as_deref();                 //    ... fast two
    }
    slow.val                                          // 4. fast has run out: slow is in the middle
}

fn main() {
    let mut head = ListNode::new(4);
    for val in [9, 1, 5, 8, 3] {
        head = ListNode { val, next: Some(Box::new(head)) }; // 3 -> 8 -> 5 -> 1 -> 9 -> 4
    }
    println!("{}", middle_value(&head));
}
```

It is different when you want to **change** the list at the place you found. A `&mut` into the list excludes every
other reference into it. So find the place as a number with shared references first, then walk there again with a
`&mut`:

```rust part
let mut link = &mut head;
for _ in 0..steps {
    link = &mut link.as_mut().unwrap().next; // the list has at least `steps` nodes
}
// *link is `head` or the `next` of a node, and you may change it now
```

Three things to know:

- The second walk does not change the cost: O(n) + O(n) is O(n). Say in the interview why you do it. "One pass" with
  two references, one of them `&mut`, needs `unsafe`.
- `link` points to a link, not to a node. That is why no dummy is needed: `head` is a link like any other.
- A `while let` with two patterns joined by `&&` needs the 2024 edition. In older code you see a `match` or an
  `if let` with a `break` inside the loop.
