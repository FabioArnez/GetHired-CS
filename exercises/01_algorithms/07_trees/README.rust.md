```rust part
pub struct TreeNode {                    // given, like LeetCode's
    pub val: i32,
    pub left: Option<Rc<RefCell<TreeNode>>>,
    pub right: Option<Rc<RefCell<TreeNode>>>,
}
type Tree = Option<Rc<RefCell<TreeNode>>>;  // a short name saves a lot of typing
```

```rust part
fn solve(node: &Tree) -> i32 {
    let Some(node) = node else { return BASE };  // what an empty subtree contributes (0, true, None, ...)
    let node = node.borrow();
    let left = solve(&node.left);        // trust the recursion: assume it is correct for subtrees
    let right = solve(&node.right);
    combine(node.val, left, right)
}
```

```rust
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn diameter(root: &Option<Rc<RefCell<TreeNode>>>) -> i32 {
    // returns the nodes on the longest downward path; best is passed along, because an inner fn sees no variables
    fn height(node: &Option<Rc<RefCell<TreeNode>>>, best: &mut i32) -> i32 {
        let Some(node) = node else { return 0 };
        let node = node.borrow();
        let (l, r) = (height(&node.left, best), height(&node.right, best));
        *best = (*best).max(l + r);      // the path that bends here
        1 + l.max(r)                     // only one arm can continue upwards
    }
    let mut best = 0;
    height(root, &mut best);
    best
}
```

```rust
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// every value in this subtree must lie between low and high, both excluded
fn ok(node: &Option<Rc<RefCell<TreeNode>>>, low: i64, high: i64) -> bool {
    let Some(node) = node else { return true };
    let node = node.borrow();
    let val = node.val as i64;           // i64: a value may be i32::MIN or i32::MAX
    low < val && val < high && ok(&node.left, low, val) && ok(&node.right, val, high)
}


pub fn valid_bst(root: &Option<Rc<RefCell<TreeNode>>>) -> bool { // alg42
    ok(root, i64::MIN, i64::MAX)
}
```

```rust
use gym::*;
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

pub fn level_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
    let mut out = vec![];
    let mut queue: VecDeque<_> = root.into_iter().collect();  // empty for None
    while !queue.is_empty() {
        let mut level = vec![];
        for _ in 0..queue.len() {        // len() read ONCE: exactly the nodes of this level
            let node = queue.pop_front().unwrap();
            let node = node.borrow();
            level.push(node.val);
            queue.extend(node.left.clone());  // clone copies the pointer, not the subtree
            queue.extend(node.right.clone());
        }
        out.push(level);
    }
    out
}
```

```rust
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

pub fn inorder(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
    let (mut out, mut stack, mut cur) = (vec![], vec![], root);
    loop {
        while let Some(node) = cur {     // run down the left spine
            cur = node.borrow().left.clone();
            stack.push(node);
        }
        let Some(node) = stack.pop() else { return out };  // next value in sorted order
        out.push(node.borrow().val);
        cur = node.borrow().right.clone();
    }
}
```
