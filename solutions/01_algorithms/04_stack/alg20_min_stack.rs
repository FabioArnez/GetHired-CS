// alg20 · Min Stack
pub struct MinStack {
    // >>> SOLUTION
    items: Vec<(i32, i32)>, // (value, minimum of this value and everything below it)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl MinStack {
    pub fn new() -> Self {
        // >>> SOLUTION
        MinStack { items: Vec::new() }
        // <<< SOLUTION
    }

    pub fn push(&mut self, x: i32) {
        // >>> SOLUTION
        let min = self.items.last().map_or(x, |&(_, m)| m.min(x));
        self.items.push((x, min));
        // <<< SOLUTION
    }

    pub fn pop(&mut self) -> i32 {
        // >>> SOLUTION
        self.items.pop().unwrap().0 // the entry below still stores the older minimum
        // <<< SOLUTION
    }

    pub fn top(&self) -> i32 {
        // >>> SOLUTION
        self.items.last().unwrap().0
        // <<< SOLUTION
    }

    pub fn get_min(&self) -> i32 {
        // >>> SOLUTION
        self.items.last().unwrap().1
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per operation (push is amortised: the vector sometimes grows), O(n) space.
// * Vec::pop and Vec::last return an Option, because the stack may be empty. The problem rules that out, so unwrap
//   is fine; a library would return Option<i32> itself.
// * Methods that only read take &self, those that change the stack take &mut self.
// <<< HIDE
