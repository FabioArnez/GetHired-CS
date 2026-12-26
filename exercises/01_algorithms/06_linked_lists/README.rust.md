```rust part
pub struct ListNode {                  // given; every node owns the rest of the list
    pub val: i32,
    pub next: Option<Box<ListNode>>,
}
// For lists with a cycle the gym uses SharedNode: Option<Rc<RefCell<SharedNode>>>, compared with Rc::ptr_eq
```

```rust
use gym::*;

pub fn from_values(values: &[i32]) -> Option<Box<ListNode>> {
    let mut dummy = ListNode::new(0);
    let mut tail = &mut dummy;         // the only loan of the list, handed on from node to node
    for &x in values {
        tail = tail.next.insert(Box::new(ListNode::new(x)));  // append; insert lends the new node back
    }
    dummy.next                         // also works when the result is empty
}
```

```rust
use gym::*;

pub fn reverse_list(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    let (mut prev, mut cur) = (None, head);
    while let Some(mut node) = cur {
        cur = node.next.take();        // save the way forward: take leaves None behind
        node.next = prev;              // flip one link
        prev = Some(node);             // advance
    }
    prev                               // new head
}
```

```rust
use gym::*;

pub fn middle(head: &Option<Box<ListNode>>) -> Option<i32> {
    let (mut slow, mut fast) = (head, head);  // two shared loans may look at the same list
    while let Some(node) = fast {
        let Some(next) = &node.next else { break };  // check BOTH before jumping two steps
        slow = &slow.as_ref()?.next;
        fast = &next.next;
    }
    slow.as_ref().map(|node| node.val)  // slow is at the middle; a list of Boxes cannot contain a cycle
}
```
