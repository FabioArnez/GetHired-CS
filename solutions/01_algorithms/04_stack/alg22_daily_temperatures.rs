// alg22 · Daily Temperatures
//
// The answer counts days, so it is a `Vec<usize>`.

pub fn daily_temperatures(temps: &[i32]) -> Vec<usize> {
    // >>> SOLUTION
    let mut wait = vec![0; temps.len()];
    let mut stack: Vec<usize> = Vec::new(); // days still waiting; their temperatures never rise from bottom to top
    for (i, &t) in temps.iter().enumerate() {
        while let Some(&j) = stack.last() {
            if t <= temps[j] {
                break; // equal is not warmer
            }
            wait[j] = i - j; // day i answers every colder day on top
            stack.pop();
        }
        stack.push(i);
    }
    wait // days left on the stack never found a warmer day: they keep 0
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (every index is pushed once and popped at most once), O(n) space.
// * `Some(&j) = stack.last()` copies the index out. With `Some(j)` the reference would still borrow the stack, and
//   stack.pop() would not compile while j is used afterwards.
// * The same loop with less nesting: while stack.last().is_some_and(|&j| temps[j] < t) with the pop inside. The index
//   then comes from pop, as an Option that has to be unwrapped.
// * i - j cannot go below 0: j was pushed before i.
// * vec![0; n] asks the system for zeroed memory, which is cheaper than pushing n zeros.
// <<< HIDE
