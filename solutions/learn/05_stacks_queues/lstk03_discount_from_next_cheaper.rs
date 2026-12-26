// lstk03 · A Discount From the Next Cheaper Item

pub fn final_prices(prices: &[i32]) -> Vec<i32> {
    let mut final_price = prices.to_vec(); // 4. what is left on the stack at the end keeps its full price
    let mut stack: Vec<usize> = Vec::new(); // positions of the items that still wait for the same or a lower price
    for (j, &x) in prices.iter().enumerate() {
        // 1. walk the input once
        // 2. Answer the waiting items: while the item on top of the stack costs x or more, pop its position
        //    and take x off the price that its customer pays.
        // >>> SOLUTION
        while let Some(&i) = stack.last() {
            if prices[i] < x {
                break;
            }
            stack.pop();
            final_price[i] -= x;
        }
        // <<< SOLUTION
        // 3. Then wait yourself: item j now waits for its own discount.
        // >>> SOLUTION
        stack.push(j);
        // <<< SOLUTION
    }
    final_price
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because each position is pushed once and popped at most once. O(n) space.
// * while let Some(&i) = stack.last() is false on an empty stack, so there is nothing to forget. The & copies the
//   position out, and the borrow of the stack ends there. That is why pop is allowed in the loop.
// * Vec::pop_if does the test and the pop together: while let Some(i) = stack.pop_if(|i| prices[*i] >= x) { ... }.
// * final is a reserved word in Rust, so the list has another name than in Python.
// <<< HIDE
