```rust
pub fn max_subarray(nums: &[i32]) -> i32 {
    let (mut best, mut cur) = (nums[0], nums[0]);  // from the data, not from 0, when values can be negative
    for &x in &nums[1..] {
        cur = x.max(cur + x);             // update the summary of "everything up to here"
        best = best.max(cur);             // and the answer
    }
    best
}
```

```rust
use std::collections::HashMap;

#[derive(Default)]
pub struct Node {
    pub children: HashMap<char, Node>,    // or [Option<Box<Node>>; 26] for lowercase letters: faster, always 26 slots
    pub is_word: bool,
}


pub fn walk<'a>(root: &'a Node, s: &str) -> Option<&'a Node> { // the node for prefix s, or None
    let mut node = root;
    for ch in s.chars() {
        node = node.children.get(&ch)?;   // `?` returns None as soon as a letter is missing
    }
    Some(node)
}
```
