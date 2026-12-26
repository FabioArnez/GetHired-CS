// llab03 · Build a Linked Deque
//
// All values are `i32`. Two neighbours lead to every node, and a `Box` has only one owner. So the usual way in safe
// Rust is this: all nodes live in one vector, and `prev` and `next` are positions in that vector. The two sentinels
// are the nodes at the positions `HEAD` and `TAIL`. A push returns the position of its new node, and `remove` and
// `move_to_front` receive one. The nodes of removed values may stay in the vector. `len(d)` is `len()`. A pop from an
// empty deque returns `None`; there is no `IndexError`. In the tests, a text such as "a" stands for a number.

struct Node {
    val: i32,
    prev: usize,
    next: usize,
}

const HEAD: usize = 0;
const TAIL: usize = 1;

pub struct LinkedDeque {
    // >>> SOLUTION
    nodes: Vec<Node>, // the two sentinels first, then every node that was ever made
    size: usize,      // how many of them are in the chain now
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl LinkedDeque {
    // --- step 1
    pub fn new() -> Self {
        // >>> SOLUTION
        let head = Node { val: 0, prev: HEAD, next: TAIL }; // its prev is never read
        let tail = Node { val: 0, prev: HEAD, next: TAIL }; // its next is never read
        LinkedDeque { nodes: vec![head, tail], size: 0 }
        // <<< SOLUTION
    }

    pub fn len(&self) -> usize {
        // >>> SOLUTION
        self.size
        // <<< SOLUTION
    }

    pub fn push_back(&mut self, x: i32) -> usize {
        // >>> SOLUTION
        let node = self.make_node(x);
        self.link_between(node, self.nodes[TAIL].prev, TAIL);
        self.size += 1;
        node
        // <<< SOLUTION
    }

    pub fn to_list(&self) -> Vec<i32> {
        // >>> SOLUTION
        let mut values = Vec::with_capacity(self.size);
        let mut cur = self.nodes[HEAD].next;
        while cur != TAIL {
            values.push(self.nodes[cur].val);
            cur = self.nodes[cur].next;
        }
        values
        // <<< SOLUTION
    }

    // --- step 2
    pub fn push_front(&mut self, x: i32) -> usize {
        // >>> SOLUTION
        let node = self.make_node(x);
        self.link_between(node, HEAD, self.nodes[HEAD].next);
        self.size += 1;
        node
        // <<< SOLUTION
    }

    // --- step 3
    pub fn pop_front(&mut self) -> Option<i32> {
        // >>> SOLUTION
        if self.size == 0 {
            return None; // the next of HEAD would be the other sentinel, which must stay
        }
        Some(self.remove(self.nodes[HEAD].next))
        // <<< SOLUTION
    }

    pub fn pop_back(&mut self) -> Option<i32> {
        // >>> SOLUTION
        if self.size == 0 {
            return None;
        }
        Some(self.remove(self.nodes[TAIL].prev))
        // <<< SOLUTION
    }

    // --- step 4
    pub fn remove(&mut self, node: usize) -> i32 {
        // >>> SOLUTION
        self.unlink(node);
        self.size -= 1;
        self.nodes[node].val
        // <<< SOLUTION
    }

    // --- step 5
    pub fn move_to_front(&mut self, node: usize) {
        // >>> SOLUTION
        self.unlink(node);
        self.link_between(node, HEAD, self.nodes[HEAD].next); // the same node again: the count is unchanged
        // <<< SOLUTION
    }

    // >>> HIDE
    /// Append a node to the vector. It is not in the chain yet: its links are set by link_between.
    fn make_node(&mut self, val: i32) -> usize {
        self.nodes.push(Node { val, prev: HEAD, next: TAIL });
        self.nodes.len() - 1
    }

    /// Put `node` between two neighbours: four links. The neighbours arrive as arguments, so they were read before any
    /// link changed.
    fn link_between(&mut self, node: usize, before: usize, after: usize) {
        self.nodes[node].prev = before;
        self.nodes[node].next = after;
        self.nodes[before].next = node;
        self.nodes[after].prev = node;
    }

    /// Take `node` out: its two neighbours point at each other. The sentinels guarantee that both exist.
    fn unlink(&mut self, node: usize) {
        let Node { prev, next, .. } = self.nodes[node];
        self.nodes[prev].next = next;
        self.nodes[next].prev = prev;
    }
    // <<< HIDE
}

// >>> HIDE
// Notes
// -----
// Costs: every method O(1) except to_list, O(n). Memory: one node per value ever pushed, plus the two sentinels.
// * The vector is the only owner. A position is a plain usize that anyone may copy, so the borrow checker has nothing
//   to refuse. The price: it no longer protects you from the position of a node that was removed.
// * A list of free positions lets a push use the place of a removed node again. Then an old position may mean another
//   node. Libraries solve this with a counter in every place (a "generation"): the crates slab and slotmap.
// * The other design is Option<Rc<RefCell<Node>>> for next and Weak for prev. With Rc in both directions, two
//   neighbours keep each other alive and are never freed. Every access needs a borrow(), checked while the program
//   runs.
// * `let Node { prev, next, .. } = self.nodes[node];` copies the two numbers out, so the following lines may change
//   the vector.
// * std::collections::LinkedList exists, but its cursors, which would give O(1) removal in the middle, are not
//   stable. VecDeque is the everyday deque: a ring buffer.
// <<< HIDE
