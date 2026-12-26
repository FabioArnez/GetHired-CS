## In Rust

Breadth first uses a `VecDeque`. `pop_front` returns an `Option`, so `while let` takes a node and tests for the end in
one line.

```rust run like=trace1
use gym::*;
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

type Tree = Option<Rc<RefCell<TreeNode>>>;

fn node(val: i32, left: Tree, right: Tree) -> Tree {
    Some(Rc::new(RefCell::new(TreeNode { val, left, right })))
}

fn main() {
    let left = node(8, node(1, None, None), node(6, None, None));
    let root = node(4, left, node(3, None, node(2, None, None)));
    let mut out = vec![];
    let mut queue = VecDeque::new();
    queue.extend(root); // an Option gives no item or one: an empty tree leaves the queue empty
    while let Some(node) = queue.pop_front() {
        let node = node.borrow();
        out.push(node.val);
        queue.extend(node.left.clone()); // adds the child if there is one
        queue.extend(node.right.clone());
    }
    println!("{out:?}");
}
```

Depth first is the same recursion as in Python. The list of results is passed as `&mut Vec`:

```rust part
fn walk(tree: &Tree, out: &mut Vec<i32>) {
    let Some(node) = tree else { return };
    let node = node.borrow();
    out.push(node.val); // before both calls: pre-order
    walk(&node.left, out);
    walk(&node.right, out);
}
```

Three things to know:

- The queue holds `Rc` values, not references. A reference to a child is valid only while its parent is borrowed, and
  that borrow ends with the round of the loop.
- For the depth, the queue holds pairs: `queue.push_back((child.clone(), depth + 1))` and
  `while let Some((node, depth)) = queue.pop_front()`.
- `vec.remove(0)` compiles and gives the right answer, but it moves all the other items: the slow queue of a Python
  list.
