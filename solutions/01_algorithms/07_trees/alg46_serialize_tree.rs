// alg46 · Serialize and Deserialize a Binary Tree
//
// Given by gym: `TreeNode { val: i32, left, right }`, with children of type `Option<Rc<RefCell<TreeNode>>>`, and
// `TreeNode::new(val)`. `None` is the empty tree. Values are any `i32`, from `i32::MIN` to `i32::MAX`.
// The advice about `join` is for Python: `push_str` on a `String` appends in place.
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;

// >>> HIDE
/// Pre-order, every token followed by a space, '#' for a missing child.
fn append_tree(tree: &Option<Rc<RefCell<TreeNode>>>, out: &mut String) {
    let Some(node) = tree else {
        out.push_str("# ");
        return;
    };
    let node = node.borrow();
    out.push_str(&node.val.to_string());
    out.push(' ');
    append_tree(&node.left, out);
    append_tree(&node.right, out);
}

/// Reads one subtree and leaves the iterator at the token behind it.
fn read_tree<'a>(tokens: &mut impl Iterator<Item = &'a str>) -> Option<Rc<RefCell<TreeNode>>> {
    let token = tokens.next().unwrap(); // our own format: every subtree has at least one token
    if token == "#" {
        return None;
    }
    let mut node = TreeNode::new(token.parse().unwrap());
    node.left = read_tree(tokens); // the same order as in append_tree: left, then right
    node.right = read_tree(tokens);
    Some(Rc::new(RefCell::new(node)))
}

// <<< HIDE
pub fn serialize(root: Option<Rc<RefCell<TreeNode>>>) -> String {
    // >>> SOLUTION
    let mut out = String::new();
    append_tree(&root, &mut out);
    out
    // <<< SOLUTION
}

pub fn deserialize(data: &str) -> Option<Rc<RefCell<TreeNode>>> {
    // >>> SOLUTION
    read_tree(&mut data.split_whitespace())
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and space for both, O(h) stack.
// * The iterator is the shared position: every call takes its tokens from the same &mut, so no index is passed around.
// * split_whitespace gives &str slices of the data: no token is copied. Collecting them into a Vec<String> would make
//   one allocation per token.
// * 'a says that the tokens live as long as the text, not as long as the iterator. The compiler asks for it, because an
//   impl Trait argument with a reference inside needs a name for its lifetime.
// * write!(out, "{} ", node.val) with std::fmt::Write avoids the small String that to_string creates.
// * unwrap is fine for text we wrote ourselves. For foreign input, return Result<Option<Rc<..>>, ParseIntError>.
// <<< HIDE
