// lstk04 · The Span of a Price

pub fn price_spans(prices: &[i32]) -> Vec<usize> {
    // >>> SOLUTION
    let mut spans = Vec::with_capacity(prices.len());
    let mut stack: Vec<usize> = Vec::new(); // positions of the days that can still stop a later day; their prices fall
    for (j, &x) in prices.iter().enumerate() {
        while stack.last().is_some_and(|&i| prices[i] <= x) {
            stack.pop(); // a day that is not higher cannot stop day j, or any later day
        }
        // The day now on top is the nearest earlier day with a higher price. The span starts on the day after it.
        spans.push(match stack.last() {
            Some(&i) => j - i,
            None => j + 1,
        });
        stack.push(j);
    }
    spans
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because each day is pushed once and popped at most once. O(n) space.
// * is_some_and puts "not empty" and the test of the top into one condition. Clearer than
//   !stack.is_empty() && prices[stack[stack.len() - 1]] <= x, and it cannot panic.
// * match forces you to think of the empty stack. The short form is stack.last().map_or(j + 1, |&i| j - i).
// * j - i cannot go below 0: every position on the stack is an earlier day.
// <<< HIDE
