## In Rust

The three steps are the same. A link is an `Option<Rc<RefCell<TreeNode>>>`, and the empty tree is `None`.

```rust run like=trace1
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

type Tree = Option<Rc<RefCell<TreeNode>>>;

fn total(tree: &Tree) -> i32 {
    let Some(node) = tree else { return 0 }; // 1. the empty tree
    let node = node.borrow();
    let left = total(&node.left);            // 2. ask both subtrees
    let right = total(&node.right);
    left + right + node.val                  // 3. combine with the node itself
}

fn node(val: i32, left: Tree, right: Tree) -> Tree {
    Some(Rc::new(RefCell::new(TreeNode { val, left, right })))
}

fn main() {
    let root = node(6, node(3, node(8, None, None), node(1, None, None)), node(4, None, None));
    println!("{}", total(&root));
}
```

The exercises pass the tree by value: `root: Option<Rc<RefCell<TreeNode>>>`. Then you have two choices:

```rust part
max_of(node.left.clone())  // the function calls itself: clone copies one pointer, not the subtree
helper(&root)              // or a second function takes &Option<..> and recurses without any clone
```

Three things to know:

- `let node = node.borrow();` keeps the borrow open until the function returns, and `&node.left` needs that. Any
  number of `borrow()` may be open at the same time. A `borrow_mut()` on the same node would panic.
- There is no limit of 1000 calls. The stack often has 8 MB on the main thread, and 2 MB on a thread that you start.
  When it is full, the program is aborted, and `catch_unwind` does not help.
- `Rc<RefCell<..>>` is the form of the interview sites. In your own code, `Option<Box<TreeNode>>` gives each node one
  owner, and a walk needs neither `borrow` nor `clone`.
