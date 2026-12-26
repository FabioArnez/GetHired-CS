## In Rust

The lab has the same four steps, and the items are `i32`. The struct owns one `Vec`, and that is all its memory:

```rust part
pub struct MinHeap {
    items: Vec<i32>, // private: the tree, level by level
}

impl MinHeap {
    pub fn new(values: Vec<i32>) -> Self { ... }
    pub fn len(&self) -> usize { ... }
    pub fn peek(&self) -> Option<i32> { ... }      // &self: only looks
    pub fn push(&mut self, x: i32) { ... }         // &mut self: changes the heap
    pub fn pop(&mut self) -> Option<i32> { ... }
    ...
    fn sift_up(&mut self, i: usize) { ... }        // no pub: a helper of your own
}
```

`peek`, `pop` and `replace` on an empty heap return `None`; there is no `IndexError`. The tests
read the field `items` through a small method that is given, `items()`. In Rust a field and a method may share a name.

`new` takes the vector by value. The caller hands it over, so nothing has to be copied.

**In the standard library** the type is `BinaryHeap`, a max-heap. `BinaryHeap::from(vec)` is `heapify`, and `peek_mut`
does the work of `replace`.

Four things to know:

- Indices are `usize` and never negative. Test `i > 0` before you compute a parent, and count down with
  `(0..n).rev()`.
- `self.items.swap(i, j)` exchanges two items. Two `&mut` into one vector at the same time do not compile (E0499).
- `first()` and `last()` return an `Option`, and `?` hands a `None` on to the caller. So the test for an empty heap
  can be one character.
- The generic version is `MinHeap<T: Ord>`. Then `peek` returns `Option<&T>`, because the item stays in the heap.
