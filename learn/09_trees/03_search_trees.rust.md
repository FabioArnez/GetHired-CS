## In Rust

Search and insert follow one path down, as in Python. With `Rc<RefCell<..>>` the insert is easiest as a recursion: an
empty link is replaced by the new node, and no `parent` is needed.

```rust run like=predict2
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

type Tree = Option<Rc<RefCell<TreeNode>>>;

fn insert(tree: &mut Tree, x: i32) {
    let Some(node) = tree else {
        *tree = Some(Rc::new(RefCell::new(TreeNode::new(x)))); // 2. attach where the walk fell off
        return;
    };
    let mut node = node.borrow_mut(); // 1. walk down as in a search
    if x < node.val { insert(&mut node.left, x) } else { insert(&mut node.right, x) }
}

fn in_order(tree: &Tree, out: &mut Vec<i32>) {
    let Some(node) = tree else { return };
    let node = node.borrow();
    in_order(&node.left, out);
    out.push(node.val);
    in_order(&node.right, out);
}

fn main() {
    let mut root = None;
    for x in [8, 3, 10, 1, 6, 4, 14] {
        insert(&mut root, x);
    }
    let mut out = vec![];
    in_order(&root, &mut out);
    println!("{out:?}");
}
```

The library has sorted collections, `BTreeSet` and `BTreeMap`. Every step costs O(log n):

```rust part
let shelf = BTreeMap::from([(10, "c"), (3, "a"), (8, "b")]);
let next = shelf.range(4..).next();       // the first key that is not less than 4: Some((&8, &"b"))
let below = shelf.range(..4).next_back(); // the last key below 4: Some((&3, &"a"))
```

Three things to know:

- `BTreeSet` and `BTreeMap` keep the keys sorted, `HashSet` and `HashMap` do not. Python's `dict` is a hash table.
  Only the sorted kind can answer "the next larger key".
- They are B-trees: a node holds several keys side by side, which reads memory faster than one node per key.
- `range(a..b)` panics when `a > b`. It does not give an empty range, as Python's slices do.
