// alg49 · Median of a Data Stream
// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub struct MedianFinder {
    // >>> SOLUTION
    low: BinaryHeap<i32>,           // max-heap: the smaller half
    high: BinaryHeap<Reverse<i32>>, // min-heap: the larger half
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl MedianFinder {
    pub fn new() -> Self {
        // >>> SOLUTION
        MedianFinder { low: BinaryHeap::new(), high: BinaryHeap::new() }
        // <<< SOLUTION
    }

    pub fn add_num(&mut self, x: i32) {
        // >>> SOLUTION
        // Route x through `low`, so that every value in low stays <= every value in high.
        self.low.push(x);
        self.high.push(Reverse(self.low.pop().unwrap()));
        if self.high.len() > self.low.len() {
            self.low.push(self.high.pop().unwrap().0); // low has the same size as high, or one more
        }
        // <<< SOLUTION
    }

    pub fn find_median(&self) -> f64 {
        // >>> SOLUTION
        let a = *self.low.peek().unwrap() as f64;
        if self.low.len() > self.high.len() {
            return a;
        }
        (a + self.high.peek().unwrap().0 as f64) / 2.0
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: add_num O(log n), find_median O(1); O(n) space.
// * BinaryHeap is a max-heap. Wrapping values in Reverse turns the order round, which gives a min-heap.
// * peek and pop return an Option. After add_num, low is never empty, so unwrap cannot fail.
// * Floats have no total order (NaN), so BinaryHeap<f64> does not compile. Integers do.
// <<< HIDE
