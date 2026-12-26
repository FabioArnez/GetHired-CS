## In Rust

The lab has the same five steps. The two lists are fields of a struct, and the methods stand in an `impl` block:

```rust part
pub struct DisjointSets {
    parent: Vec<usize>, // the struct owns both lists
    size: Vec<usize>,
    ...
}

impl DisjointSets {
    pub fn new(n: usize) -> Self { ... }
    pub fn find(&mut self, x: usize) -> Option<usize> { ... } // &mut: path compression writes
    ...
}
```

The parents are indices and not references. A forest of nodes that refer to each other would need `Rc<RefCell<..>>`.
With indices there is one owner, the struct, and the memory is freed when it goes out of scope.

An item that does not exist gives `None` in place of an `IndexError`. The method `parent()` lends the list of parents to
the tests. A field and a method may have the same name in Rust.

The standard library has no union-find. The crate `petgraph` has one, but interviews expect you to write it.

Four things to know:

- `find` takes `&mut self`, so every method that calls it needs `&mut self` too, also a pure question like `connected`.
- `self.size[self.find(x)?]` does not compile: `self.size` is borrowed while `find` wants all of `self`. Store the root
  in a variable first.
- `self.parent.get(x)` gives an `Option`, and `?` hands a `None` on to the caller. So the test whether an item exists
  costs one character.
- `(0..n).collect()` makes the list 0, 1, 2 and so on, if the type of the target is known to be a `Vec`.
