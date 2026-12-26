## In Rust

The four steps stay the same, but you cannot copy a link: you move it. `take()` moves the node out of a link and
leaves `None` there.

```rust run like=trace2
use gym::*;

fn remove_above(head: Option<Box<ListNode>>, limit: i32) -> Option<Box<ListNode>> {
    let mut dummy = ListNode { val: 0, next: head }; // 1. put a dummy in front
    let mut prev = &mut dummy;                     // 2. stand one node early
    while let Some(mut node) = prev.next.take() {  //    the node behind prev, out of the list
        if node.val > limit {
            prev.next = node.next.take();          // 3. rewire: skip the node ...
        } else {
            prev = prev.next.insert(node);         // 3. ... or put it back and step. Never both.
        }
    }
    dummy.next                                     // 4. the first real node, whichever it is now
}

fn main() {
    let mut head = None;
    for val in [4, 8, 2, 9, 7] {
        head = Some(Box::new(ListNode { val, next: head })); // 7 -> 9 -> 2 -> 8 -> 4
    }
    let first = remove_above(head, 5).unwrap();
    println!("{} {}", first.val, first.next.unwrap().val);
}
```

To put a node behind `prev`, take the rest, and give it to the new node:

```rust
use gym::*;

fn insert_after(prev: &mut ListNode, val: i32) {
    let rest = prev.next.take();
    prev.next = Some(Box::new(ListNode { val, next: rest }));
}
```

Four things to know:

- `prev.next.insert(node)` stores the node and returns a `&mut` to it, which is the new `prev`.
- The wrong order of two links, the trap of this lesson, does not compile: a box that has been moved into one link
  cannot be moved into another (E0382). What can still happen: you `take()` the rest and forget to attach it. Then it
  is freed.
- The skipped node is freed at the end of the round. That is why its `next` is taken out first: a box that goes away
  takes everything behind it along.
- `prev` borrows from `dummy`. You can use `dummy.next` again only after the last use of `prev`, as in the last line.
