// llab04 · Build a Binary Heap
//
// All items are `i32`. On an empty heap `peek`, `pop` and `replace` return `None`; there is no `IndexError`. `new`
// receives the starting items, and an empty vector for an empty heap. Do not use `BinaryHeap` or `sort`. The tests
// read the field `items` through the given method `items()`.

pub struct MinHeap {
    items: Vec<i32>, // the tree, level by level: the children of items[i] are items[2i+1], items[2i+2]
}

impl MinHeap {
    pub fn new(values: Vec<i32>) -> Self {
        let mut heap = MinHeap { items: values };
        if !heap.items.is_empty() {
            heap.heapify(); // step 3
        }
        heap
    }

    /// For the tests.
    pub fn items(&self) -> &Vec<i32> {
        &self.items
    }

    // --- step 1
    pub fn len(&self) -> usize {
        // >>> SOLUTION
        self.items.len()
        // <<< SOLUTION
    }

    pub fn peek(&self) -> Option<i32> {
        // >>> SOLUTION
        self.items.first().copied()
        // <<< SOLUTION
    }

    pub fn push(&mut self, x: i32) {
        // >>> SOLUTION
        self.items.push(x); // the only place that keeps the shape rule: the next free position
        self.sift_up(self.items.len() - 1);
        // <<< SOLUTION
    }

    /// The item at index i may be smaller than its parent: move it up until it is not.
    fn sift_up(&mut self, i: usize) {
        // >>> SOLUTION
        let mut i = i;
        while i > 0 {
            let parent = (i - 1) / 2;
            if self.items[i] >= self.items[parent] {
                break;
            }
            self.items.swap(i, parent);
            i = parent;
        }
        // <<< SOLUTION
    }

    // --- step 2
    pub fn pop(&mut self) -> Option<i32> {
        // >>> SOLUTION
        if self.items.is_empty() {
            return None;
        }
        let top = self.items.swap_remove(0); // the last item takes the place of the top, so there is no gap
        self.sift_down(0); // does nothing if the heap is empty now
        Some(top)
        // <<< SOLUTION
    }

    /// The item at index i may be larger than a child: move it down until it is not.
    fn sift_down(&mut self, i: usize) {
        // >>> SOLUTION
        let mut i = i;
        while 2 * i + 1 < self.items.len() {
            // a leaf has no children
            let mut child = 2 * i + 1;
            if child + 1 < self.items.len() && self.items[child + 1] < self.items[child] {
                child += 1; // the smaller child, so that what moves up is no larger than its new sibling
            }
            if self.items[child] >= self.items[i] {
                break;
            }
            self.items.swap(i, child);
            i = child;
        }
        // <<< SOLUTION
    }

    // --- step 3
    pub fn heapify(&mut self) {
        // >>> SOLUTION
        for i in (0..self.items.len() / 2).rev() {
            self.sift_down(i); // from the last item that has a child, back to the root
        }
        // <<< SOLUTION
    }

    // --- step 4
    pub fn replace(&mut self, x: i32) -> Option<i32> {
        // >>> SOLUTION
        let top = std::mem::replace(self.items.first_mut()?, x); // `?`: an empty heap returns None here
        self.sift_down(0); // the shape did not change, so only the order needs repair: one sift down
        Some(top)
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Costs: peek and len O(1); push, pop and replace O(log n); heapify O(n). Memory: the vector and nothing else.
// * swap_remove(0) is made for this step: it returns the first item and puts the last one in its place, in O(1).
//   remove(0) would move every item, O(n), and would break the order of the tree.
// * (0..n / 2).rev() counts down and ends after 0. With a usize the test `i >= 0` is always true, and i -= 1 at 0
//   panics in a debug build.
// * self.items.swap(i, j) exchanges two elements. std::mem::swap(&mut self.items[i], &mut self.items[j]) does not
//   compile: two &mut into one vector (E0499).
// * The generic version is MinHeap<T: Ord>. Then peek returns Option<&T>, because the heap keeps the item.
// * The library version is BinaryHeap<Reverse<i32>>. BinaryHeap::from(vec) is the O(n) heapify, and changing the
//   value behind peek_mut is the replace.
// <<< HIDE
