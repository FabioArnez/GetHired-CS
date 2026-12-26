// lgraph01 · Where One-Way Streets Lead

pub fn one_way_reach(n: usize, streets: &[(usize, usize)], start: usize) -> Vec<usize> {
    let mut adj: Vec<Vec<usize>> = vec![vec![]; n]; // adj[u]: the junctions one street away from u
    for &(u, v) in streets {
        // A street leads from u to v, and not back. Enter it in the adjacency list.
        // >>> SOLUTION
        adj[u].push(v);
        // <<< SOLUTION
    }
    let mut seen = vec![false; n]; // 1. start: marked, and on the stack
    seen[start] = true;
    let mut stack = vec![start];
    // 4. repeat until nothing waits
    while let Some(node) = stack.pop() {
        // 2. a node was taken
        for &nb in &adj[node] {
            // 3. look at each neighbour: one that has not been seen is marked and put on the stack
            // >>> SOLUTION
            if !seen[nb] {
                seen[nb] = true;
                stack.push(nb);
            }
            // <<< SOLUTION
        }
    }
    (0..n).filter(|&v| seen[v]).collect() // in ascending order already
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + number of streets) time and space.
// * The nodes are numbers from 0 to n - 1, so a Vec<bool> does the work of the set in the lesson. It needs no
//   hashing, and reading it from 0 to n - 1 gives the answer in order without a sort.
// * `while let Some(node) = stack.pop()` is the whole loop of the walk: it takes a node, and it ends when nothing
//   waits.
// * `for &nb in &adj[node]` only borrows adj. seen and stack are other variables, so they can be changed inside the
//   loop.
// * `vec![vec![]; n]` clones the empty list n times. In Python, `[[]] * n` would give n names for one list.
// <<< HIDE
