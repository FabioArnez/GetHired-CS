// lgraph02 · Round the Closed Junctions

use std::collections::HashSet;

pub fn can_travel(n: usize, roads: &[[usize; 2]], start: usize, goal: usize, closed: &HashSet<usize>) -> bool {
    // >>> SOLUTION
    if closed.contains(&start) || closed.contains(&goal) {
        return false;
    }
    let mut adj = vec![vec![]; n];
    for &[u, v] in roads {
        adj[u].push(v);
        adj[v].push(u); // a two-way road is entered in both directions
    }
    let mut seen = vec![false; n];
    seen[start] = true;
    let mut stack = vec![start];
    while let Some(node) = stack.pop() {
        if node == goal {
            return true; // no need to walk the rest
        }
        for &nb in &adj[node] {
            // a closed junction never gets onto the stack
            if !seen[nb] && !closed.contains(&nb) {
                seen[nb] = true;
                stack.push(nb);
            }
        }
    }
    false
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + number of roads) time and space.
// * Another way: set seen[c] = true for every closed junction before the walk. The test in the loop is then one test.
// * The pattern `&[u, v]` takes a road apart. It needs no check, because the type says that a road has two junctions.
// * A recursive walk is not safe here: the stack of the main thread is about 8 MB, that of another thread 2 MB. A
//   chain of 100 000 junctions can need more, and a stack overflow stops the program at once.
// <<< HIDE
