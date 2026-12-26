// lgraph09 · Within Budget

use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};

pub fn within_budget(roads: &HashMap<String, Vec<(String, i32)>>, start: &str, budget: i32) -> Vec<String> {
    // 1. the best cost known so far for every node
    let mut best: HashMap<&str, i32> = roads.keys().map(|node| (node.as_str(), i32::MAX)).collect();
    best.insert(start, 0);
    let mut done: HashSet<&str> = HashSet::new(); // the settled nodes
    let mut heap = BinaryHeap::from([Reverse((0, start))]); // (cost, node); Reverse puts the smallest entry on top
    // 2. the smallest known cost comes out first
    while let Some(Reverse((cost, node))) = heap.pop() {
        if done.contains(node) {
            continue; // a stale entry: skip it
        }
        // The nodes come out in order of cost. If this one costs more than the budget, the search is over.
        // >>> SOLUTION
        if cost > budget {
            break;
        }
        // <<< SOLUTION
        done.insert(node); // settled, and within the budget
        // 3. relax the edges that leave it
        for (nb, w) in &roads[node] {
            // Is the route to `nb` through `node` cheaper than the best one known so far? Then write its
            // cost down and put an entry for `nb` on the heap.
            // >>> SOLUTION
            if cost + w < best[nb.as_str()] {
                best.insert(nb, cost + w);
                heap.push(Reverse((cost + w, nb)));
            }
            // <<< SOLUTION
        }
    }
    let mut answer: Vec<String> = done.into_iter().map(String::from).collect();
    answer.sort();
    answer
}

// >>> HIDE
// Notes
// -----
// Complexity: O((V + E) log V) time in the worst case, far less when the budget is small.
// * i32::MAX stands for "no route known yet". It is only compared, never added to: i32::MAX + w would panic.
// * The cost comes first in the tuple, because tuples are compared from left to right. Without Reverse the heap would
//   hand out the most expensive node first.
// * f64 has no total order, so it cannot stand in a heap. Costs with a fraction are counted in a smaller unit
//   (cents), or wrapped in a type that uses total_cmp.
// * A BinaryHeap cannot lower the value of an entry. A second entry is pushed, and `done` skips the old one.
// <<< HIDE
