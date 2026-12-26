// lpy07 · Cancel Equal Neighbours

pub fn cancel_pairs(s: &str) -> String {
    let mut stack: Vec<char> = Vec::new(); // 1. who leaves first? the most recent survivor: a stack, top on the right
    for ch in s.chars() {
        let meets_partner: bool;
        // 2. Check before you take: set `meets_partner` to true if there is a survivor on top of the stack
        //    and it is equal to ch, and to false otherwise.
        // >>> SOLUTION
        meets_partner = stack.last() == Some(&ch);
        // <<< SOLUTION
        if meets_partner {
            // 3. Take from the cheap end: the survivor on top disappears together with ch.
            // >>> SOLUTION
            stack.pop();
            // <<< SOLUTION
        } else {
            // 4. Put the new item in at the right end: ch survives for now.
            // >>> SOLUTION
            stack.push(ch);
            // <<< SOLUTION
        }
    }
    stack.into_iter().collect()
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and O(n) space. Each letter is pushed at most once and popped at most once.
// * last() returns None for an empty stack, and None is not equal to Some(&ch). So one comparison asks both questions,
//   and there is no check to forget. stack[stack.len() - 1] would panic on an empty stack.
// * last() gives a reference to the top, Option<&char>. That is why the other side is Some(&ch).
// * pop() returns an Option<char>. Here nobody needs it, and dropping it is allowed.
// * An iterator of chars collects into a String. A String has push and pop too, and stack.ends_with(ch) would be the
//   question for its top.
// <<< HIDE
