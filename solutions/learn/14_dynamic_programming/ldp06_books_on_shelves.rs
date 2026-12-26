// ldp06 · Books on Shelves

pub fn lowest_bookcase(books: &[(i32, i32)], width: i32) -> i32 {
    // >>> SOLUTION
    let n = books.len();
    let mut cost = vec![i32::MAX; n + 1]; // cost[i]: the lowest bookcase for the first i books
    cost[0] = 0; // no books, no shelf
    for i in 1..=n {
        let (mut used, mut tallest) = (0, 0); // the last shelf: its thickness so far and its tallest book
        // It holds the books j .. i - 1.
        for j in (0..i).rev() {
            let (thickness, height) = books[j];
            used += thickness;
            if used > width {
                break; // book j does not fit any more, and neither does a longer shelf
            }
            tallest = tallest.max(height);
            cost[i] = cost[i].min(cost[j] + tallest);
        }
    }
    cost[n]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * b) time (b = the largest number of books on one shelf), O(n) space.
// * (0..i).rev() counts down from i - 1 to 0 and stops there. A while loop with a usize that is lowered below 0 would
//   panic.
// * i32::MAX + tallest would panic too. It cannot happen here, because every cost[j] with j < i is filled already: a
//   single book always fits on a shelf. If some cells can stay unknown, use Option<i32>, or saturating_add.
// * vec![i32::MAX; n + 1] works for n = 0 as well: one cell, and the answer is cost[0].
// <<< HIDE
