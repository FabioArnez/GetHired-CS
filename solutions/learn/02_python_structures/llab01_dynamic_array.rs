// llab01 · Build a Dynamic Array
//
// The array holds values of one type here, `i32`, and an index is a `usize`, so it cannot be negative. The errors are
// those of `Vec`: `get` returns `None` for a bad index and `pop` returns `None` on an empty array, while `set`,
// `insert` and `delete` panic for a bad index.
// The block is an array with a fixed number of slots. vec![0; 4].into_boxed_slice() makes one with four zeros. Its type
// is Box<[i32]>, and len() gives its number of slots.

pub struct DynamicArray {
    // >>> SOLUTION
    slots: Box<[i32]>, // the block: its length is the capacity
    used: usize,       // the slots in use: the values are in slots[0] to slots[used - 1]
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl DynamicArray {
    // --- step 1
    pub fn new() -> Self {
        // >>> SOLUTION
        DynamicArray { slots: vec![0; 4].into_boxed_slice(), used: 0 }
        // <<< SOLUTION
    }

    pub fn len(&self) -> usize {
        // >>> SOLUTION
        self.used
        // <<< SOLUTION
    }

    pub fn capacity(&self) -> usize {
        // >>> SOLUTION
        self.slots.len()
        // <<< SOLUTION
    }

    // --- step 2 (and step 3: growth)
    pub fn append(&mut self, x: i32) {
        // >>> SOLUTION
        if self.used == self.slots.len() {
            self.grow();
        }
        self.slots[self.used] = x; // the first spare slot
        self.used += 1;
        // <<< SOLUTION
    }

    // --- step 2 (and step 4: the index check)
    pub fn get(&self, i: usize) -> Option<i32> {
        // >>> SOLUTION
        if i < self.used { Some(self.slots[i]) } else { None }
        // <<< SOLUTION
    }

    // --- step 4
    pub fn set(&mut self, i: usize, x: i32) {
        // >>> SOLUTION
        assert!(i < self.used, "index {i} out of range for length {}", self.used);
        self.slots[i] = x;
        // <<< SOLUTION
    }

    // --- step 5
    pub fn pop(&mut self) -> Option<i32> {
        // >>> SOLUTION
        if self.used == 0 {
            return None;
        }
        self.used -= 1;
        Some(self.slots[self.used]) // the slot is spare from now on; an i32 needs no clearing
        // <<< SOLUTION
    }

    // --- step 6
    pub fn insert(&mut self, i: usize, x: i32) {
        // >>> SOLUTION
        assert!(i <= self.used, "insert index {i} out of range for length {}", self.used); // i == used is an append
        if self.used == self.slots.len() {
            self.grow();
        }
        for j in (i..self.used).rev() {
            self.slots[j + 1] = self.slots[j]; // from the end, so that nothing is overwritten too early
        }
        self.slots[i] = x;
        self.used += 1;
        // <<< SOLUTION
    }

    pub fn delete(&mut self, i: usize) -> i32 {
        // >>> SOLUTION
        assert!(i < self.used, "index {i} out of range for length {}", self.used);
        let x = self.slots[i];
        for j in i + 1..self.used {
            self.slots[j - 1] = self.slots[j]; // forwards: every value moves into the slot on its left
        }
        self.used -= 1;
        x
        // <<< SOLUTION
    }
    // >>> HIDE

    /// Move every value to a block with twice as many slots: O(n), but rare.
    fn grow(&mut self) {
        let mut bigger = vec![0; 2 * self.slots.len()].into_boxed_slice();
        for i in 0..self.used {
            bigger[i] = self.slots[i];
        }
        self.slots = bigger; // drops the old block
    }
    // <<< HIDE
}

// >>> HIDE
// Notes
// -----
// Complexity: get, set, pop, len and capacity O(1); append O(1) amortised; insert and delete O(n - i). Memory: O(n).
// * self.slots = bigger moves the new block into the field and drops the old one at once. You free nothing by hand, so
//   you cannot forget it.
// * The check against `used` is your own work. slots[i] panics only if i is at least the capacity, and a spare slot is
//   below that.
// * Check before you change anything. A panic in the middle would leave a broken array to whoever catches it.
// * For any type the block would be Box<[Option<T>]>, and take() moves a value out of a slot. Vec<T> leaves its spare
//   slots without any value instead, so nothing has to be filled. That needs `unsafe` inside.
// * The library names: append is push (Vec::append moves in a whole other vector), delete is remove, and set is
//   v[i] = x. swap_remove(i) fills the gap with the last value: O(1), but the order changes.
// * Vec grows by doubling too. It starts with no block at all, and with_capacity(n) asks for the final size at once.
// <<< HIDE
