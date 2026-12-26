// alg56 · Course Schedule: Cycles and Topological Order
//
// Courses are `usize`, so they can be used as an index at once.

// >>> HIDE
use std::collections::VecDeque;

#[derive(Clone, Copy, PartialEq)]
enum State {
    Unseen,
    OnPath,
    Done,
}

/// DFS from `course`: does it find an edge back into the current path?
fn has_cycle(course: usize, graph: &[Vec<usize>], state: &mut [State]) -> bool {
    state[course] = State::OnPath;
    for &next in &graph[course] {
        if state[next] == State::OnPath || (state[next] == State::Unseen && has_cycle(next, graph, state)) {
            return true;
        }
    }
    state[course] = State::Done; // fully explored: never look at it again
    false
}

// <<< HIDE
pub fn can_finish(num_courses: usize, prerequisites: &[[usize; 2]]) -> bool {
    // >>> SOLUTION
    // DFS with three colours. (Kahn's algorithm, as in find_order, works just as well.)
    let mut graph = vec![vec![]; num_courses];
    for &[course, before] in prerequisites {
        graph[before].push(course);
    }
    let mut state = vec![State::Unseen; num_courses];
    (0..num_courses).all(|course| state[course] == State::Done || !has_cycle(course, &graph, &mut state))
    // <<< SOLUTION
}

pub fn find_order(num_courses: usize, prerequisites: &[[usize; 2]]) -> Vec<usize> {
    // >>> SOLUTION
    // Kahn's algorithm: repeatedly take a course whose prerequisites are all taken.
    let mut graph = vec![vec![]; num_courses];
    let mut missing = vec![0; num_courses]; // number of prerequisites not yet taken (the in-degree)
    for &[course, before] in prerequisites {
        graph[before].push(course);
        missing[course] += 1;
    }
    let mut ready: VecDeque<usize> = (0..num_courses).filter(|&course| missing[course] == 0).collect();
    let mut order = Vec::with_capacity(num_courses);
    while let Some(course) = ready.pop_front() {
        order.push(course);
        for &next in &graph[course] {
            missing[next] -= 1;
            if missing[next] == 0 {
                ready.push_back(next); // its last prerequisite was just taken
            }
        }
    }
    // Courses on (or behind) a cycle are never ready.
    if order.len() == num_courses { order } else { vec![] }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time and space for both functions.
// * A closure cannot call itself, so the DFS is a function, and graph and state are passed on: one shared borrow, one
//   mutable borrow. A &mut [State] can be handed to the recursive call and used again afterwards (a reborrow).
// * An enum for the three states reads better than 0, 1, 2, and the compiler refuses a fourth one. PartialEq allows
//   ==, Clone allows vec![State::Unseen; n].
// * Recursion is fine for chains of 500 courses. For chains of any length prefer Kahn: a stack overflow aborts the
//   program, it is not a panic.
// * filter borrows missing only until collect has finished, so the loop below may change it.
// * Option<Vec<usize>> would be the clearer return type: here [] stands for "no order exists".
// <<< HIDE
