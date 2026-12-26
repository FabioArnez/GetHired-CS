// lstk02 · The Time a Task Spends on Itself

pub fn own_times(log: &[(String, String, i32)]) -> Vec<(String, i32)> {
    // >>> SOLUTION
    let mut stack: Vec<(i32, i32)> = Vec::new(); // per running task: (start time, time used by the tasks inside it)
    let mut result = Vec::new();
    for (kind, name, t) in log {
        if kind == "start" {
            stack.push((*t, 0)); // an opener waits, with an empty partial result
        } else {
            let (started, nested) = stack.pop().unwrap(); // the closer pops what it needs
            let whole = t - started;
            result.push((name.clone(), whole - nested));
            if let Some(outer) = stack.last_mut() {
                outer.1 += whole; // the task around this one must not count this time as its own
            }
        }
    }
    result
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space (the stack is as deep as the nesting).
// * last_mut() gives Option<&mut (i32, i32)>: the entry is changed where it is, on the stack. It is None for a task
//   that runs inside no other one, so the test for an empty stack needs no extra line.
// * unwrap on pop is a promise: the log is correct, so an "end" always finds an open task. If the log can be wrong,
//   return an Option or a Result instead.
// * The loop borrows the events, so kind and name are &String and t is &i32. Only the names in the answer are cloned.
// * match kind.as_str() { "start" => .., _ => .. } is the same choice: a String is matched as a &str.
// <<< HIDE
