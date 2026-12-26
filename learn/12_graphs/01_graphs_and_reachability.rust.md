## In Rust

The steps are the same. A `HashMap` from a node to a `Vec` of neighbours is the adjacency list, a `HashSet` holds the
marks, and a `Vec` is the stack.

```rust run like=trace1
use std::collections::{HashMap, HashSet};

fn main() {
    let adj = HashMap::from([
        ('A', vec!['B', 'C']),
        ('B', vec!['A', 'C', 'D']),
        ('C', vec!['A', 'B', 'E']),
        ('D', vec!['B']),
        ('E', vec!['C', 'F']),
        ('F', vec!['E']),
        ('G', vec![]),
    ]);
    let mut seen = HashSet::from(['A']); // 1. start: marked, and on the stack
    let mut stack = vec!['A'];
    // 4. repeat until nothing waits
    while let Some(node) = stack.pop() {
        // 2. a node was taken
        for &nb in &adj[&node] {
            // 3. look at each neighbour
            if seen.insert(nb) {
                stack.push(nb);
            }
        }
    }
    let mut reached: Vec<char> = seen.into_iter().collect();
    reached.sort();
    println!("{reached:?}");
}
```

In most interview problems the nodes are the numbers 0 to n - 1. Then no hashing is needed:

```rust
let n = 5;
let mut adj: Vec<Vec<usize>> = vec![vec![]; n]; // adj[u]: the neighbours of u
let mut seen = vec![false; n];                  // seen[u]: has u been marked?
adj[3].push(4);
adj[4].push(3);
```

Three things to know:

- `seen.insert(nb)` marks the node and says whether it was new. So one line does the question and the marking.
- Nodes that hold references to each other do not work in Rust, because each reference would need an owner that lives
  longer. The usual graph is a list of lists of indices, as above.
- A closure cannot call itself. A recursive walk is a function
  `fn visit(adj: &[Vec<usize>], node: usize, seen: &mut Vec<bool>)`: `adj` is only read, `seen` is lent to be changed
  and handed on at every call.
