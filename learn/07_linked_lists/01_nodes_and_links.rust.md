## In Rust

A link is an `Option<Box<ListNode>>`: either `None`, or a box that **owns** the next node. To read a list you do not
take it apart. You walk with a reference.

```rust run like=trace1
pub struct ListNode {
    pub val: i32,
    pub next: Option<Box<ListNode>>,
}

fn largest(head: &ListNode) -> i32 {
    let mut result = head.val;
    let mut cur = Some(head);            // 1. start at the head
    while let Some(node) = cur {         // 2. stop at None
        result = result.max(node.val);   // 3. use the node
        cur = node.next.as_deref();      // 4. step along the link
    }
    result
}

fn main() {
    let mut head = ListNode { val: 6, next: None };
    for x in [2, 8, 5] {
        head = ListNode { val: x, next: Some(Box::new(head)) }; // 5 -> 8 -> 2 -> 6
    }
    println!("{}", largest(&head));
}
```

`as_deref` turns the `&Option<Box<ListNode>>` in the node into an `Option<&ListNode>`, which is what `cur` holds. When
a function receives `head: &Option<Box<ListNode>>`, the same walk needs no conversion:

```rust part
let mut cur = head;
while let Some(node) = cur {
    cur = &node.next;
}
```

Three things to know:

- `cur = node.next` without `&` tries to move the rest of the list out of a borrowed node. The compiler refuses with
  E0507. Write `&node.next` to read, and `node.next.take()` to take the rest away from a node that you own.
- Each node has one owner. So there is no second name for a node as in Python, and `a.next = b` moves `b` into `a`:
  after that line `b` cannot be used.
- To build a list at its back, keep a `&mut` to the empty link at its end. "How Rust runs", lesson "Nodes: Box, Rc and
  RefCell", has the four lines.
