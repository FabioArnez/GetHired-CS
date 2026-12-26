// llab05 · Build Union-Find
//
// Two things differ from the text of the exercise:
// * `parent()` is a method that returns your list of parents, because the tests look at the trees through it. They only
//   read it.
// * There are no exceptions. `find`, `union`, `connected` and `size_of` return an Option, and `None` stands for the
//   IndexError: the item does not exist. An item is a usize, so there are no negative numbers to refuse.

pub struct DisjointSets {
    // >>> SOLUTION
    parent: Vec<usize>, // parent[x] == x: x is a root
    size: Vec<usize>,   // size[r] is the number of items under the root r; stale for every other item
    groups_left: usize, // the number of roots, so that count() is O(1)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl DisjointSets {
    // --- step 1 (and step 3: the sizes)
    pub fn new(n: usize) -> Self {
        // >>> SOLUTION
        DisjointSets { parent: (0..n).collect(), size: vec![1; n], groups_left: n }
        // <<< SOLUTION
    }

    pub fn parent(&self) -> &Vec<usize> {
        // >>> SOLUTION
        &self.parent
        // <<< SOLUTION
    }

    // --- step 1 (and step 4: path compression)
    pub fn find(&mut self, x: usize) -> Option<usize> {
        // >>> SOLUTION
        let mut root = *self.parent.get(x)?; // None for an item that does not exist
        while self.parent[root] != root {
            root = self.parent[root]; // first walk: only look for the root
        }
        let mut at = x;
        while self.parent[at] != root {
            at = std::mem::replace(&mut self.parent[at], root); // second walk: hang the path under the root
        }
        Some(root)
        // <<< SOLUTION
    }

    pub fn count(&self) -> usize {
        // >>> SOLUTION
        self.groups_left
        // <<< SOLUTION
    }

    // --- step 2 (and step 3: by size)
    pub fn union(&mut self, a: usize, b: usize) -> Option<bool> {
        // >>> SOLUTION
        let (mut top, mut under) = (self.find(a)?, self.find(b)?);
        if top == under {
            return Some(false); // one group already: neither the count nor a size may change
        }
        if self.size[top] < self.size[under] {
            std::mem::swap(&mut top, &mut under); // `<` keeps a's root on top in a tie
        }
        self.parent[under] = top; // a root is re-hung, so its whole tree comes along
        self.size[top] += self.size[under];
        self.groups_left -= 1;
        Some(true)
        // <<< SOLUTION
    }

    pub fn connected(&mut self, a: usize, b: usize) -> Option<bool> {
        // >>> SOLUTION
        Some(self.find(a)? == self.find(b)?)
        // <<< SOLUTION
    }

    // --- step 3
    pub fn size_of(&mut self, x: usize) -> Option<usize> {
        // >>> SOLUTION
        let root = self.find(x)?;
        Some(self.size[root])
        // <<< SOLUTION
    }

    // --- step 5
    pub fn groups(&mut self) -> Vec<Vec<usize>> {
        // >>> SOLUTION
        let mut result: Vec<Vec<usize>> = vec![];
        let mut place = vec![None; self.parent.len()]; // place[r]: where the group of the root r stands in result
        // Ascending, so the lists and their order come out sorted.
        for x in 0..self.parent.len() {
            let Some(root) = self.find(x) else { continue }; // every x exists
            let at = *place[root].get_or_insert_with(|| {
                result.push(vec![]);
                result.len() - 1
            });
            result[at].push(x);
        }
        result
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: practically O(1) for each operation of a long series, O(n) for new and for groups.
// * find changes the list (path compression), so it takes &mut self, and so do connected and size_of. A question then
//   needs an exclusive borrow of the structure, which surprises people who use it.
// * `self.parent.get(x)?` is the test and the way out in one step: get gives None outside the list, and ? returns it.
// * `self.size[self.find(x)?]` does not compile: self.size is borrowed for the index while find wants all of self.
//   Take the root first, in a line of its own.
// * mem::replace writes root into the cell and returns the old value, so the way up is not lost.
// * The parents are indices and not references. A forest of nodes that point to each other would need
//   Rc<RefCell<..>>.
// * `union` is a weak keyword: it has a meaning only where a type is declared, so it can be the name of a method.
// <<< HIDE
