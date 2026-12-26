// alg60 · Redundant Connection
//
// Rust has no recursion limit, but the stack has a fixed size (often 8 MB, 2 MB in a new thread), and exceeding it
// aborts the program. So the advice about deep recursion holds here too. Nodes are `usize`; the answer is `[u, v]`.

// >>> HIDE
struct DisjointSets {
    parent: Vec<usize>, // parent[x] == x: x is the root of its set
    size: Vec<usize>,   // number of nodes in the tree of a root
}

impl DisjointSets {
    fn new(n: usize) -> Self {
        DisjointSets { parent: (0..n).collect(), size: vec![1; n] }
    }

    fn find(&mut self, mut x: usize) -> usize {
        while self.parent[x] != x {
            self.parent[x] = self.parent[self.parent[x]]; // path halving: every other node skips one level
            x = self.parent[x];
        }
        x
    }

    /// Joins the sets of a and b; false if they were one set already.
    fn union(&mut self, a: usize, b: usize) -> bool {
        let (mut a, mut b) = (self.find(a), self.find(b));
        if a == b {
            return false;
        }
        if self.size[a] < self.size[b] {
            (a, b) = (b, a);
        }
        self.parent[b] = a; // hang the smaller tree under the larger one
        self.size[a] += self.size[b];
        true
    }
}

// <<< HIDE
pub fn find_redundant_connection(edges: &[[usize; 2]]) -> [usize; 2] {
    // >>> SOLUTION
    let mut sets = DisjointSets::new(edges.len() + 1); // nodes start at 1
    for &[u, v] in edges {
        if !sets.union(u, v) {
            return [u, v]; // the first edge that closes a cycle is the last cycle edge in the input
        }
    }
    panic!("no redundant edge")
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n alpha(n)) time, practically linear; O(n) space.
// * find takes &mut self, because it shortens the paths. A closure over parent would keep it borrowed between the
//   calls, so a struct with methods (or a function that takes &mut [usize]) is the natural form.
// * (self.find(a), self.find(b)) compiles: the first mutable borrow ends when the call returns its number.
// * The parents are indices into a Vec, not references: nodes that point to each other are no problem that way.
// * In real code, return Option<[usize; 2]> instead of the panic. Here the problem promises an answer.
// <<< HIDE
