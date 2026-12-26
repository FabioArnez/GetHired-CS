+++
id = "rust4"
title = "Nodes: Box, Rc and RefCell"
minutes = 45
tier = "core"
requires = ["rust1", "rust2"]
leads_to = ["alg31", "alg37"]
summary = "Walk, change and take apart lists of Box and trees of Rc<RefCell> without fighting the borrow checker."
+++

**After this lesson you can** walk through a linked list and change it with `take`, and read and change a tree whose nodes
are shared.

## Start with a guess

`ListNode` is defined as below. The gym gives it to you with `use gym::*;`, as interview sites do.

```rust
pub struct ListNode {
    pub val: i32,
    pub next: Option<Box<ListNode>>,
}
```

::: predict
What does this program print? `take` moves the value out of an `Option` and leaves `None` in its place.

```rust
use gym::*;

fn main() {
    let mut head = Some(Box::new(ListNode { val: 1, next: None }));
    let taken = head.take();
    println!("{} {}", head.is_none(), taken.unwrap().val);
}
```

`take` is how you move something out of a place that you only borrowed, or that you want to use again: the place keeps
a valid value, `None`.
:::

## Lists: `Option<Box<ListNode>>`

A `Box` owns one value on the heap. A node owns its `next` node, that one owns the next, and the variable `head` owns the
whole chain. There is one owner per node, so there are no cycles and no second pointer to a node.

**To read**, walk with a reference:

```rust run
use gym::*;

fn main() {
    let mut head = None;
    for val in [3, 2, 1] {
        head = Some(Box::new(ListNode { val, next: head })); // the old list becomes its tail
    }

    let mut cur = &head;
    while let Some(node) = cur {
        print!("{} ", node.val);
        cur = &node.next;
    }
    println!();
}
```

**To take a list apart**, own the current node and `take` its rest. This is the shape of most list exercises:

```rust part
let mut cur = head;                      // cur owns the list
while let Some(mut node) = cur {
    cur = node.next.take();              // cut the rest off, and go on with it
    // ... node stands alone now: attach it wherever you like
}
```

**To build a list at its end**, keep a `&mut` to the empty place where the next node goes:

```rust part
let mut head = None;
let mut end = &mut head;                 // the place for the next node
for val in values {
    end = &mut end.insert(Box::new(ListNode { val, next: None })).next;
}
```

::: quiz
In the loop above, why `node.next.take()` and not simply `node.next`?

- [ ] `take` is faster :: Both move one pointer. The difference is what stays behind.
- [x] After `cur = node.next` the node has a hole and can no longer be used as a whole :: Right. Its field was moved out, so you could not attach `node` anywhere. `take` leaves `None` there, and the node stays complete.
- [ ] `node.next` would copy the rest of the list :: Nothing is copied in Rust unless you write `clone`. This is a move.
- [ ] `take` frees the rest of the list :: It hands the rest over to `cur`. It would be freed only if nobody kept it.
:::

## Trees: `Option<Rc<RefCell<TreeNode>>>`

A tree could use `Box` too. Interview sites use `Rc<RefCell<TreeNode>>`, because some problems need two pointers to the same
node. Read the type from the outside:

- `Option`: there may be no node.
- `Rc`: a counted pointer. `Rc::clone(&node)` makes another owner of **the same** node, in O(1). The node is freed with
  its last owner.
- `RefCell`: moves the borrow check to run time. `borrow()` lends the content to read, `borrow_mut()` to change.

```rust run
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

fn total(tree: &Option<Rc<RefCell<TreeNode>>>) -> i32 {
    let Some(node) = tree else { return 0 };
    let node = node.borrow();
    node.val + total(&node.left) + total(&node.right)
}

fn main() {
    let leaf = |val| Some(Rc::new(RefCell::new(TreeNode { val, left: None, right: None })));
    let root = Some(Rc::new(RefCell::new(TreeNode { val: 1, left: leaf(2), right: leaf(3) })));
    println!("{}", total(&root));
}
```

::: predict
What does this program print?

```rust
use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    let a = Rc::new(RefCell::new(5));
    let b = Rc::clone(&a);
    *b.borrow_mut() += 1;
    println!("{} {}", a.borrow(), Rc::strong_count(&a));
}
```

`Rc::clone` does not copy the number. `a` and `b` own the same cell, so the change made through `b` is seen through `a`, and
the count of owners is 2.
:::

`RefCell` keeps the rule "many readers or one writer". It checks it while the program runs: `borrow_mut()` panics when
somebody else still holds a loan. Keep loans short. In `let left = node.borrow().left.clone();` the loan ends with the
line.

::: quiz
`p` and `q` are two `Rc<RefCell<TreeNode>>`. How do you ask whether they are the same node of the tree?

- [ ] `p == q` :: This compares the contents, here the whole subtrees. Two different nodes can have equal contents.
- [ ] `p.borrow().val == q.borrow().val` :: Values may repeat in a tree.
- [x] `Rc::ptr_eq(&p, &q)` :: Yes. It compares the addresses.
- [ ] `Rc::strong_count(&p) == Rc::strong_count(&q)` :: The number of owners says nothing about who is owned.
:::

## When it becomes a fight

For structures with many links (doubly linked lists, graphs), keep all nodes in one `Vec` and link them with **indices**.
A `usize` is copied freely, and nobody borrows anything. Say it in the interview: it is a respected answer, not a way out.

## Your turn

::: exercise lrust07 complete
Walk along a borrowed list and add up its values. Look at the constraints before you choose the type of the sum.
:::

::: exercise lrust08 write
You own the list this time, and you give back what is left of it.
:::

::: explain
Why can a list built from `Option<Box<ListNode>>` never contain a cycle, and what would you use instead if a problem
needs one?
---
Every node has exactly one owner, its predecessor. In a cycle, the node where the circle closes would need two. With
`Rc<RefCell<Node>>` a node can have several owners, so a cycle is possible (it is then never freed, unless the closing
link is a `Weak`). The other way is to keep the nodes in a `Vec` and link them with indices.
:::
