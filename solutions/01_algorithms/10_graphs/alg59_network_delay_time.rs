// alg59 · Network Delay Time
//
// An edge is a tuple `(u, v, w)`. Where the problem says `heapq`, use `std::collections::BinaryHeap`, which is a
// max-heap.

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn network_delay_time(times: &[(usize, usize, i32)], n: usize, k: usize) -> i32 {
    // >>> SOLUTION
    let mut graph = vec![vec![]; n + 1]; // node -> (neighbour, weight); nodes start at 1
    for &(u, v, w) in times {
        graph[u].push((v, w));
    }
    let mut settled = vec![false; n + 1];
    let mut waiting = n; // nodes the signal has not reached yet
    let mut heap = BinaryHeap::from([Reverse((0, k))]); // min-heap of (time, node)
    while let Some(Reverse((time, u))) = heap.pop() {
        if settled[u] {
            continue; // stale entry: u was reached earlier
        }
        settled[u] = true; // the smallest time in the heap: nothing can reach u faster (weights >= 0)
        waiting -= 1;
        if waiting == 0 {
            return time; // nodes are settled in order of time, so this is the last one
        }
        for &(v, w) in &graph[u] {
            if !settled[v] {
                heap.push(Reverse((time + w, v)));
            }
        }
    }
    -1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O((V + E) log V) time, O(V + E) space.
// * Reverse around the whole tuple gives a min-heap. The time must come first, because tuples compare from the left.
// * The pattern Some(Reverse((time, u))) takes the entry apart at once: no .0.0.
// * BinaryHeap cannot lower a key, so better entries are pushed and old ones skipped.
// * f64 weights do not compile, because f64 is not Ord: write a small struct whose Ord uses total_cmp.
// * &graph[u] borrows graph, and the pushes change heap: two different variables, so the borrow checker is content.
// <<< HIDE
