// llab06 · Build a Counting Trie
//
// What differs from the text of the exercise:
// * `children` is a `BTreeMap` that holds the nodes themselves: a node owns the nodes below it.
// * There is no ValueError. `add` returns a bool: `false` for the empty string, which changes nothing, else `true`.
// * The tests cannot see how often you read `children`. They measure the time on a large trie instead.
use std::collections::BTreeMap;

/// One node of the trie. It stands for one prefix: the letters on the way from the root down to it.
#[derive(Default)]
struct Node {
    children: BTreeMap<char, Node>, // letter -> the node for this node's prefix followed by that letter
    ends: usize,                    // how many added words end exactly here
    passes: usize,                  // how many added words start with this node's prefix (step 2)
}

pub struct CountingTrie {
    // >>> SOLUTION
    root: Node,   // the empty prefix: every word passes through it
    nodes: usize, // the number of nodes, so that node_count() is O(1)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl CountingTrie {
    // --- step 1 (and step 3: the number of nodes)
    pub fn new() -> Self {
        // >>> SOLUTION
        CountingTrie { root: Node::default(), nodes: 1 }
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: passes; step 3: the number of nodes)
    pub fn add(&mut self, word: &str) -> bool {
        // >>> SOLUTION
        if word.is_empty() {
            return false; // the empty string is not a word
        }
        let mut node = &mut self.root;
        node.passes += 1;
        for ch in word.chars() {
            node = node.children.entry(ch).or_insert_with(|| {
                self.nodes += 1; // runs only when the letter is new
                Node::default()
            });
            node.passes += 1; // this word starts with the prefix of every node on its way
        }
        node.ends += 1; // the mark that tells a word from a mere prefix
        true
        // <<< SOLUTION
    }

    pub fn count(&self, word: &str) -> usize {
        // >>> SOLUTION
        self.walk(word).map_or(0, |node| node.ends) // the root's `ends` is always 0, so count("") is 0
        // <<< SOLUTION
    }

    // --- step 2
    pub fn count_prefix(&self, prefix: &str) -> usize {
        // >>> SOLUTION
        self.walk(prefix).map_or(0, |node| node.passes)
        // <<< SOLUTION
    }

    // --- step 3
    pub fn remove(&mut self, word: &str) -> bool {
        // >>> SOLUTION
        if self.count(word) == 0 {
            return false; // look before changing anything: a failed remove leaves no trace
        }
        let mut node = &mut self.root;
        node.passes -= 1;
        for (i, ch) in word.char_indices() {
            if node.children[&ch].passes == 1 {
                // Only this copy uses the child, so only the rest of this word hangs below it.
                node.children.remove(&ch);
                self.nodes -= word.len() - i; // the child and one node for every letter after it
                return true;
            }
            node = node.children.get_mut(&ch).unwrap(); // it is there: count has just walked this way
            node.passes -= 1;
        }
        node.ends -= 1;
        true
        // <<< SOLUTION
    }

    pub fn node_count(&self) -> usize {
        // >>> SOLUTION
        self.nodes
        // <<< SOLUTION
    }

    // --- step 4
    pub fn complete(&self, prefix: &str) -> Vec<String> {
        // >>> SOLUTION
        let mut words = vec![];
        if let Some(start) = self.walk(prefix) {
            Self::collect(start, &mut prefix.to_string(), &mut words);
        }
        words
        // <<< SOLUTION
    }

    // >>> HIDE
    /// The node that stands for `text`, or None if no added word starts with it.
    fn walk(&self, text: &str) -> Option<&Node> {
        let mut node = &self.root;
        for ch in text.chars() {
            node = node.children.get(&ch)?;
        }
        Some(node)
    }

    /// Append every word at or below `node`: the node's own word first, then its children by letter.
    fn collect(node: &Node, word: &mut String, words: &mut Vec<String>) {
        if node.ends > 0 {
            words.push(word.clone());
        }
        for (&ch, child) in &node.children {
            word.push(ch); // a BTreeMap is walked in the order of its keys
            Self::collect(child, word, words);
            word.pop();
        }
    }
    // <<< HIDE
}

// >>> HIDE
// Notes
// -----
// Costs: add, count, count_prefix and remove take one step per letter, however many words the trie holds. complete
// visits the nodes of the prefix and those below it.
// * A map can hold the nodes directly, because it keeps its content on the heap. With an array of 26 children, each
//   needs a Box: Option<Box<Node>>.
// * entry(ch).or_insert_with(..) looks the letter up once, for "make it if it is missing" and "step down". The
//   closure may change self.nodes while node borrows self.root: they are two different fields.
// * let mut node = &mut self.root and then node = the child is the way to walk down with the right to change. The old
//   borrow ends when node moves on, so there is no way back up. This is why remove looks at the child from its
//   parent.
// * BTreeMap keeps the letters sorted, so complete needs no sort. A HashMap has no order.
// <<< HIDE
