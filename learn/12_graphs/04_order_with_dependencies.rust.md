## In Rust

The procedure is the same. The maps borrow the names from `adj` as `&str`, and the answer for a cycle is `None`.

```rust run like=trace1
use std::collections::{HashMap, VecDeque};

fn rounds(adj: &HashMap<&str, Vec<&str>>) -> Option<i32> {
    let mut indeg: HashMap<&str, i32> = adj.keys().map(|&node| (node, 0)).collect();
    for next in adj.values().flatten() {
        *indeg.entry(next).or_insert(0) += 1; // 1. count the in-degrees
    }
    // 2. collect what waits for nothing, together with its round
    let mut queue: VecDeque<(&str, i32)> =
        adj.keys().filter(|&&node| indeg[node] == 0).map(|&node| (node, 1)).collect();
    let (mut taken, mut last) = (0, 0);
    while let Some((node, round)) = queue.pop_front() {
        // 3. a node was taken
        taken += 1;
        last = round;
        for &next in &adj[node] {
            let count = indeg.entry(next).or_insert(0);
            *count -= 1; // 4. lower the count
            if *count == 0 {
                queue.push_back((next, round + 1)); // 5. collect what has become free
            }
        }
    }
    (taken == adj.len()).then_some(last) // fewer taken than exist: a cycle
}

fn main() {
    let adj = HashMap::from([
        ("boil", vec!["brew"]),
        ("slice", vec!["toast"]),
        ("brew", vec!["serve"]),
        ("toast", vec!["serve"]),
        ("serve", vec!["eat"]),
        ("eat", vec![]),
    ]);
    if let Some(n) = rounds(&adj) {
        println!("{n}");
    }
}
```

Three things to know:

- `indeg[next] -= 1` does not compile for a `HashMap`: `[]` only reads. Go through `entry` or `get_mut`. With tasks 0 to
  n - 1 a `Vec<usize>` is simpler, and there `indeg[next] -= 1` works.
- The loop walks over `adj` and changes `indeg` and `queue`. That is allowed, because they are separate variables.
  Inside one struct, a method on `self` would borrow all of them together.
- The order of a `HashMap` changes from run to run. When several orders are right, yours may differ each time. For the
  smallest name first, use a `BinaryHeap` with `Reverse`.
