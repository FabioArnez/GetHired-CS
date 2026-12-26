// alg35 · LRU Cache
//
// A doubly linked list with owned nodes fights the borrow checker. Common way out: keep the nodes in a `Vec` and link
// them with indices.

// >>> HIDE
use std::collections::HashMap;

struct Node {
    key: i32,
    value: i32,
    prev: usize,
    next: usize,
}

const HEAD: usize = 0; // sentinels: nodes[HEAD].next is the most recently used, nodes[TAIL].prev the least
const TAIL: usize = 1;

// <<< HIDE
pub struct LRUCache {
    capacity: usize,
    // >>> SOLUTION
    nodes: Vec<Node>,           // the nodes link to each other by index
    index: HashMap<i32, usize>, // key -> its place in nodes
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl LRUCache {
    pub fn new(capacity: usize) -> Self {
        // >>> SOLUTION
        let sentinel = || Node { key: 0, value: 0, prev: HEAD, next: TAIL };
        LRUCache { capacity, nodes: vec![sentinel(), sentinel()], index: HashMap::new() }
        // <<< SOLUTION
    }

    // >>> HIDE
    fn unlink(&mut self, i: usize) {
        let (prev, next) = (self.nodes[i].prev, self.nodes[i].next);
        self.nodes[prev].next = next;
        self.nodes[next].prev = prev;
    }

    fn push_front(&mut self, i: usize) {
        let first = self.nodes[HEAD].next;
        (self.nodes[i].prev, self.nodes[i].next) = (HEAD, first);
        self.nodes[HEAD].next = i;
        self.nodes[first].prev = i;
    }

    // <<< HIDE
    pub fn get(&mut self, key: i32) -> i32 {
        // >>> SOLUTION
        let Some(&i) = self.index.get(&key) else { return -1 };
        self.unlink(i); // a successful get makes the key the most recent
        self.push_front(i);
        self.nodes[i].value
        // <<< SOLUTION
    }

    pub fn put(&mut self, key: i32, value: i32) {
        // >>> SOLUTION
        let i = if let Some(&i) = self.index.get(&key) {
            self.nodes[i].value = value; // update: move to the front, never evict
            self.unlink(i);
            i
        } else if self.index.len() == self.capacity {
            let lru = self.nodes[TAIL].prev; // full: the least recently used node is reused for the new key
            self.unlink(lru);
            self.index.remove(&self.nodes[lru].key);
            (self.nodes[lru].key, self.nodes[lru].value) = (key, value);
            lru
        } else {
            self.nodes.push(Node { key, value, prev: HEAD, next: TAIL });
            self.nodes.len() - 1
        };
        self.index.insert(key, i);
        self.push_front(i);
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per operation on average, O(capacity) memory.
// * Indices instead of pointers ("arena"): the Vec owns every node, links are plain numbers, and the compiler has
//   nothing to object to. The nodes also lie next to each other in memory.
// * The version with Rc<RefCell<Node>> and Weak for prev works, but it is longer and checks borrows at run time.
// * get takes &mut self because it changes the order: say so when you design the interface.
// * Real code would return Option<i32> from get instead of -1.
// <<< HIDE
