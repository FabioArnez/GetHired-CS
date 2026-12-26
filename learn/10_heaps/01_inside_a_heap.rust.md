## In Rust

The heap is a `Vec`, and the indices are of type `usize`. The program that counts the parents looks like this:

```rust run like=trace1
fn main() {
    let h = [1, 4, 2, 6, 5, 8, 3, 7];
    let n = h.len();
    let mut parents = 0;
    for i in 0..n {
        let left = 2 * i + 1;
        if left >= n {
            break; // no left child, so no right child either: all the others are leaves
        }
        parents += 1;
    }
    println!("{parents} parents, {} leaves", n - parents);
}
```

You rarely write this yourself. `BinaryHeap` from the standard library is a **max-heap**. For a min-heap, put every
item into the wrapper `Reverse`, which turns the order round:

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

let mut heap = BinaryHeap::from(vec![Reverse(6), Reverse(3), Reverse(8)]); // O(n), like heapify
heap.push(Reverse(5));
let smallest: Option<&Reverse<i32>> = heap.peek(); // looks, O(1)
assert_eq!(smallest, Some(&Reverse(3)));
if let Some(Reverse(x)) = heap.pop() {
    assert_eq!(x, 3); // the pattern takes the wrapper off
}
```

Four things to know:

- `peek()` and `pop()` return an `Option`. An empty heap is `None`, not an error.
- `(i - 1) / 2` with `i = 0` is a subtraction below zero for a `usize`. A debug build panics, and a release build goes
  on with a huge index. Test `i > 0` before you ask for the parent.
- `iter()` and `into_vec()` give the items in no useful order. For sorted items use `into_sorted_vec()`, which is
  ascending and costs O(n log n).
- The items must implement `Ord`. An `f64` does not, because NaN cannot be compared, so `push(1.5)` does not compile.
  Use whole numbers, or a small type of your own that orders with `total_cmp`.
