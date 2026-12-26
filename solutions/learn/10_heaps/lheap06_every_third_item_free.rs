// lheap06 · Every Third Item Is Free
//
// Each price fits in an `i32`. The amount to pay is a sum of up to 10^5 prices, so it is an `i64`.

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn amounts_to_pay(prices: &[i32]) -> Vec<i64> {
    // >>> SOLUTION
    let mut free: BinaryHeap<i32> = BinaryHeap::new(); // the lower group: the dearest free item on top
    let mut paid: BinaryHeap<Reverse<i32>> = BinaryHeap::new(); // the upper group: the cheapest paid item on top
    let mut to_pay = 0; // always the sum of `paid`
    let mut amounts = Vec::with_capacity(prices.len());
    for (i, &price) in prices.iter().enumerate() {
        // 1. enter on the right side of the border
        if free.peek().is_some_and(|&dearest| price < dearest) {
            free.push(price);
        } else {
            paid.push(Reverse(price));
            to_pay += i64::from(price);
        }
        // 2. repair the sizes: at most one item is on the wrong side
        let want = (i + 1) / 3;
        if free.len() < want {
            if let Some(Reverse(cheapest)) = paid.pop() {
                to_pay -= i64::from(cheapest);
                free.push(cheapest);
            }
        } else if free.len() > want
            && let Some(dearest) = free.pop()
        {
            to_pay += i64::from(dearest);
            paid.push(Reverse(dearest));
        }
        amounts.push(to_pay); // 3. the sum is up to date
    }
    amounts
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time per item, O(n log n) in total, O(n) memory.
// * The sum needs an i64: 10^5 prices of 10^5 are 10^10. to_pay gets its type from the i64 values added to it.
// * BinaryHeap is a max-heap. Reverse gives the min-heap, and the type shows which group is which.
// * BinaryHeap has no way to add up or to look at its items in order: iter() visits them in the order of the vector
//   inside. That is one more reason to keep the sum in a variable.
// * pop() returns an Option. The sizes guarantee that the heap is not empty here, so unwrap() would not fail either.
// <<< HIDE
