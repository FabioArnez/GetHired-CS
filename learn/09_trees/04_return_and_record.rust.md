## In Rust

The two jobs stay apart in the same way. Rust has no `nonlocal`: the record is a variable of the outer function, and
the helper gets it as `&mut i32`.

```rust run like=trace1
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

type Tree = Option<Rc<RefCell<TreeNode>>>;

fn total(tree: &Tree, best: &mut i32) -> i32 {
    let Some(node) = tree else { return 0 };
    let node = node.borrow();
    let left = total(&node.left, best);
    let right = total(&node.right, best);
    *best = (*best).max((left - right).abs()); // record: the gap at this node
    left + right + node.val                    // return: what the parent needs
}

fn largest_gap(root: &Tree) -> i32 {
    let mut best = 0;
    total(root, &mut best);
    best
}

fn node(val: i32, left: Tree, right: Tree) -> Tree {
    Some(Rc::new(RefCell::new(TreeNode { val, left, right })))
}

fn main() {
    let root = node(5, node(10, node(4, None, None), None), node(3, None, node(9, None, None)));
    println!("{}", largest_gap(&root));
}
```

When the parent needs two things, return a tuple:

```rust part
let (left_sum, left_nodes) = scan(&node.left);
let (right_sum, right_nodes) = scan(&node.right);
(left_sum + right_sum + node.val, left_nodes + right_nodes + 1)
```

Three things to know:

- The `*` is needed to change the number: `*best = ..`. The same `&mut` can be passed to one call after the other,
  because each call gives it back when it returns.
- A closure cannot call itself, so the helper is a function (it may stand inside the other one). A function sees no
  variables from outside, therefore the record is a parameter.
- An average needs `f64::from(sum) / f64::from(nodes)`, with two `i32`. Between integers, `/` cuts the fraction off,
  and Rust never mixes integers and floats by itself.
