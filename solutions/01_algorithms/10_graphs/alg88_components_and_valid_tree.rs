// alg88 · Connected Components and Graph Valid Tree
//
// Nodes are `usize`, so they can be used as an index at once.

// >>> HIDE
/// The root of the set of x.
fn find(parent: &mut [usize], mut x: usize) -> usize {
    while parent[x] != x {
        parent[x] = parent[parent[x]]; // path halving keeps the trees shallow
        x = parent[x];
    }
    x
}

// <<< HIDE
pub fn count_components(n: usize, edges: &[[usize; 2]]) -> usize {
    // >>> SOLUTION
    // Union-find: start with n single nodes; each edge that joins two different sets removes one.
    let mut parent: Vec<usize> = (0..n).collect();
    let mut size = vec![1; n];
    let mut components = n;
    for &[u, v] in edges {
        let (mut a, mut b) = (find(&mut parent, u), find(&mut parent, v));
        if a == b {
            continue; // connected already: the count does not change
        }
        if size[a] < size[b] {
            (a, b) = (b, a);
        }
        parent[b] = a; // hang the smaller tree under the larger one
        size[a] += size[b];
        components -= 1;
    }
    components
    // <<< SOLUTION
}

pub fn valid_tree(n: usize, edges: &[[usize; 2]]) -> bool {
    // >>> SOLUTION
    // A tree on n nodes has exactly n - 1 edges. With that many, connected and acyclic are the same.
    if edges.len() + 1 != n {
        return false;
    }
    let mut graph = vec![vec![]; n];
    for &[u, v] in edges {
        graph[u].push(v);
        graph[v].push(u);
    }
    let mut seen = vec![false; n];
    seen[0] = true;
    let mut todo = vec![0];
    let mut reached = 0;
    while let Some(u) = todo.pop() {
        reached += 1;
        for &v in &graph[u] {
            if !seen[v] {
                seen[v] = true;
                todo.push(v);
            }
        }
    }
    reached == n
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: count_components O((n + E) alpha(n)) time, O(n) space. valid_tree O(n + E) time and space, and O(1) when
//   the number of edges already decides.
// * valid_tree can be written as: n - 1 edges and count_components(n, edges) == 1. Say it: reuse is a good answer.
// * edges.len() + 1 != n instead of edges.len() != n - 1: with usize, n - 1 panics for n = 0.
// * find is a function that takes &mut [usize]. As a closure it would keep parent mutably borrowed, and
//   parent[b] = a would not compile between two calls.
// * parent[parent[x]] on the right-hand side is fine: usize is Copy, so the read is finished before the write.
// * A recursive DFS on a path of 10^5 nodes can overflow the stack, and that aborts the program (it is no panic).
// <<< HIDE
