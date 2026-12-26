## In Rust

The stack becomes a `VecDeque`: `push_back` at one end, `pop_front` at the other end. The answer is a `BTreeMap`, only
because it prints its keys in order.

```rust run like=trace1
use std::collections::{BTreeMap, HashMap, VecDeque};

fn distances(adj: &HashMap<char, Vec<char>>, start: char) -> BTreeMap<char, i32> {
    let mut dist = BTreeMap::from([(start, 0)]); // 1. the start has distance 0
    let mut queue = VecDeque::from([start]);     //    and waits in the queue
    // 4. repeat until the queue is empty
    while let Some(node) = queue.pop_front() {
        // 2. a node was taken from the front
        for &nb in &adj[&node] {
            // 3. a neighbour without a distance
            if !dist.contains_key(&nb) {
                dist.insert(nb, dist[&node] + 1);
                queue.push_back(nb);
            }
        }
    }
    dist
}

fn main() {
    let adj = HashMap::from([
        ('A', vec!['B', 'C']),
        ('B', vec!['A', 'D']),
        ('C', vec!['A', 'D', 'E']),
        ('D', vec!['B', 'C', 'F']),
        ('E', vec!['C']),
        ('F', vec!['D']),
    ]);
    println!("{:?}", distances(&adj, 'A'));
}
```

With nodes 0 to n - 1, two vectors do the work of the dicts. This reads the path back from the goal:

```rust
let came_from = vec![None, Some(0), Some(0), Some(1)]; // who led to each node; None for the start
let mut path = vec![3];
while let Some(before) = came_from[path[path.len() - 1]] {
    path.push(before);
}
path.reverse();
assert_eq!(path, [0, 1, 3]);
```

Three things to know:

- A `Vec` with `remove(0)` also behaves like a queue, but it moves all the other elements every time.
- To go round by round, write `for _ in 0..queue.len()`. The range is made once, before the first pass, so nodes that
  are added during the round wait for the next one.
- `vec![None; n]` with `Option<usize>` says "no distance yet" in the type. `usize::MAX` as a mark is shorter, but
  `usize::MAX + 1` panics when you forget the test.
