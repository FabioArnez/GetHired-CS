## In Rust

The lab has the same five steps, and the values are `i32`. What changes is the link. In a doubly linked list two
neighbours lead to every node, and a `Box` has only one owner. So the design with a `Box` for each link does not work
here.

**The usual way in safe Rust** is a vector that owns all nodes, with positions as links. This is called an arena:

```rust part
struct Node<T> {
    val: T,
    prev: usize, // positions in the vector, not references
    next: usize,
}
```

A position is a plain number: you can copy it, store it twice, and change the vector while you hold it. The two
sentinels are the first two nodes of the vector, so "is this the tail sentinel?" is a comparison of numbers. A push
returns the position of its node, and that is what `remove` and `move_to_front` receive.

**The other way** uses `Option<Rc<RefCell<Node>>>` for `next` and `Weak` for `prev`. With `Rc` in both directions the
neighbours would keep each other alive, and nothing would ever be freed. Each access then needs a `borrow()` or
`borrow_mut()`, and two of them at the wrong moment panic while the program runs. Mention it, and choose the arena.

**In the standard library** `VecDeque` is the everyday deque, a ring buffer in one block of memory. `LinkedList`
exists, but removal in the middle through a cursor is not in stable Rust, so it cannot do what this lab does.

Four things to know:

- `self.link(node, self.nodes[TAIL].prev, TAIL)` compiles: numbers are copied out before the method begins. A
  reference `&self.nodes[TAIL]` that you keep while you call a `&mut self` method does not (E0502).
- You cannot hold `&mut self.nodes[a]` and `&mut self.nodes[b]` at the same time. Set the links one after the other,
  each with its own index.
- The borrow checker does not protect positions. A position that you use after its node was removed still leads
  somewhere. Say that this is the price of an arena.
- There are no exceptions. A pop returns an `Option`, and `None` means that the deque was empty.
