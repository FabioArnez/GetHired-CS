## In Rust

Two heaps that face each other need no minus signs here. The lower group is a max-heap, the upper group holds
`Reverse`, and the compiler refuses a number that crosses the border without the change:

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

struct Groups {
    rest: BinaryHeap<i32>,           // the highest of the lower group on top
    prize: BinaryHeap<Reverse<i32>>, // the lowest of the upper group on top
}
```

The other pair, first wait and then compete, has two min-heaps:

```rust run like=run2
use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn print_order(jobs: &[(u32, u32, char)]) -> Vec<char> {
    // (arrives, pages, name): the next arrival on top
    let mut future: BinaryHeap<_> = jobs.iter().map(|&job| Reverse(job)).collect();
    let mut present = BinaryHeap::new(); // (pages, arrives, name): the shortest job on top
    let mut now = 0;
    let mut order = Vec::new();
    while !future.is_empty() || !present.is_empty() {
        if present.is_empty() && let Some(Reverse((arrives, _, _))) = future.peek() {
            now = now.max(*arrives); // nothing to print: wait for the next arrival
        }
        while let Some(&Reverse((arrives, pages, name))) = future.peek() && arrives <= now {
            future.pop(); // everybody who has arrived crosses the border
            present.push(Reverse((pages, arrives, name)));
        }
        if let Some(Reverse((pages, _, name))) = present.pop() {
            order.push(name);
            now += pages; // the printer is busy until then
        }
    }
    order
}

fn main() {
    let jobs = [(0, 5, 'A'), (1, 4, 'B'), (2, 1, 'C'), (3, 2, 'D'), (20, 1, 'E')];
    println!("{:?}", print_order(&jobs));
}
```

Four things to know:

- `peek()` borrows the heap. Copy the numbers out in the pattern, with `&Reverse(..)`, and you may call `pop()` in the
  body of the same loop.
- An item crosses the border with `if let Some(x) = rest.pop() { prize.push(Reverse(x)); }`. `pop` hands you the item
  itself, so nothing is copied, and there is no empty heap to fear.
- `rest.len() - prize.len()` panics in a debug build if `prize` is larger. Compare the lengths, or add on the other
  side.
- A `BinaryHeap` cannot remove an item from the middle. If old items must leave, use a `BTreeMap` from value to count,
  or a `BTreeSet` of `(value, index)`.
