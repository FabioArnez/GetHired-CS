## In Rust

The heap is a `BinaryHeap` with `Reverse` round each entry. The cost comes first in the tuple, because tuples are
compared from left to right.

```rust run like=run1
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

type Roads = HashMap<char, Vec<(char, u32)>>;

fn cheapest(roads: &Roads, start: char, target: char) -> Option<u32> {
    // 1. the best cost known so far for every node
    let mut best: HashMap<char, u32> = roads.keys().map(|&town| (town, u32::MAX)).collect();
    best.insert(start, 0);
    let mut heap = BinaryHeap::from([Reverse((0, start))]);
    // 2. the smallest known cost comes out first
    while let Some(Reverse((cost, node))) = heap.pop() {
        if cost > best[&node] {
            continue; // a stale entry: skip it
        }
        if node == target {
            return Some(cost); // settled means final: stop here
        }
        // 3. relax the edges that leave it
        for &(nb, w) in &roads[&node] {
            if cost + w < best[&nb] {
                best.insert(nb, cost + w);
                heap.push(Reverse((cost + w, nb)));
            }
        }
    }
    None // the heap ran empty: no route to the target
}

fn main() {
    let roads = HashMap::from([
        ('S', vec![('A', 2), ('T', 10)]),
        ('A', vec![('S', 2), ('B', 3)]),
        ('B', vec![('A', 3), ('T', 1)]),
        ('T', vec![('S', 10), ('B', 1)]),
    ]);
    println!("{:?}", cheapest(&roads, 'S', 'T'));
}
```

The test for stale entries needs no set here: an old entry holds a cost that is larger than the best one known now.

Three things to know:

- `Reverse` is taken off by the pattern: `Some(Reverse((cost, node)))`. Forget it at one `push`, and the compiler
  complains, because the heap has one type of entry.
- `u32::MAX` stands for infinity, but `u32::MAX + 1` is an overflow. Only compare with it. An unsigned cost has one more
  advantage: a road with a negative cost cannot be written down.
- Every part of the entry needs an order, also the node. A struct in the heap must implement `Ord`, and a cost of type
  `f64` has none.
