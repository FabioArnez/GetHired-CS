```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn heap_operations(mut items: Vec<i32>, k: usize) {
    let mut biggest: BinaryHeap<i32> = BinaryHeap::new();  // a MAX-heap: the largest comes first
    biggest.push(5);                                       // O(log n)
    let _top: Option<&i32> = biggest.peek();               // O(1)
    let _out: Option<i32> = biggest.pop();                 // O(log n), None when empty
    let mut smallest = BinaryHeap::from([Reverse(3), Reverse(1)]);  // Reverse makes it a min-heap; from is O(n)
    if let Some(Reverse(x)) = smallest.pop() {
        assert_eq!(x, 1);
    }
    if let Some(mut top) = smallest.peek_mut() {
        *top = Reverse(7);                                 // replace the first one: a single O(log n) step
    }
    items.select_nth_unstable_by(k, |a, b| b.cmp(a));      // O(n): the k largest are now items[..k]
    // floats are not Ord: use (f64::total_cmp) in a wrapper, or multiply and round to integers
}
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn k_largest(nums: &[i32], k: usize) -> Vec<i32> {
    let mut heap = BinaryHeap::new();            // min-heap with the k largest so far
    for &x in nums {
        if heap.len() < k {
            heap.push(Reverse(x));
        } else if let Some(mut weakest) = heap.peek_mut()
            && x > weakest.0
        {
            *weakest = Reverse(x);               // beats the weakest of the top k
        }
    }
    heap.into_iter().map(|Reverse(x)| x).collect()  // heap.peek() is the k-th largest
}
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

#[derive(Default)]
pub struct RunningMedian {
    low: BinaryHeap<i32>,                        // max-heap with the smaller half
    high: BinaryHeap<Reverse<i32>>,              // min-heap with the larger half
}

impl RunningMedian {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn add(&mut self, x: i32) {
        self.low.push(x);                        // route through low: keeps low <= high
        self.high.extend(self.low.pop().map(Reverse));
        if self.high.len() > self.low.len() {    // keep len(low) == len(high) (+1)
            self.low.extend(self.high.pop().map(|Reverse(x)| x));
        }
    }

    pub fn median(&self) -> f64 {
        let low = f64::from(*self.low.peek().unwrap());
        if self.low.len() > self.high.len() {
            return low;
        }
        (low + f64::from(self.high.peek().unwrap().0)) / 2.0
    }
}
```
