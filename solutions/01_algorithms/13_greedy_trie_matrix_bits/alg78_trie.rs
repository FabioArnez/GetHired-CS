// alg78 · Implement a Trie
// >>> HIDE
#[derive(Default)]
struct Node {
    children: [Option<Box<Node>>; 26], // one slot per letter, all None at first
    is_word: bool,
}

// <<< HIDE
pub struct Trie {
    // >>> SOLUTION
    root: Node, // the node for the empty prefix
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl Trie {
    pub fn new() -> Self {
        // >>> SOLUTION
        Trie { root: Node::default() }
        // <<< SOLUTION
    }

    // >>> HIDE
    /// The node for prefix `s`, or None if no inserted word starts with `s`.
    fn walk(&self, s: &str) -> Option<&Node> {
        let mut node = &self.root;
        for b in s.bytes() {
            node = node.children[(b - b'a') as usize].as_deref()?;
        }
        Some(node)
    }

    // <<< HIDE
    pub fn insert(&mut self, word: &str) {
        // >>> SOLUTION
        let mut node = &mut self.root;
        for b in word.bytes() {
            node = node.children[(b - b'a') as usize].get_or_insert_default();
        }
        node.is_word = true; // mark the end; the path alone only says "prefix"
        // <<< SOLUTION
    }

    pub fn search(&self, word: &str) -> bool {
        // >>> SOLUTION
        self.walk(word).is_some_and(|node| node.is_word)
        // <<< SOLUTION
    }

    pub fn starts_with(&self, prefix: &str) -> bool {
        // >>> SOLUTION
        self.walk(prefix).is_some()
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(L) per operation. Memory: one node per letter that is not shared, 26 pointers each.
// * A node must own its children through a Box: a struct cannot contain itself, its size would be infinite.
// * as_deref turns &Option<Box<Node>> into Option<&Node>, which ? can unwrap on the way down.
// * get_or_insert_default creates the child when it is missing and returns &mut to it. With a HashMap<char, Node>
//   the same step is node.children.entry(c).or_default(), and no Box is needed.
// <<< HIDE
