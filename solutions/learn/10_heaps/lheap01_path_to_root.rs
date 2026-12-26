// lheap01 · The Path to the Root

pub fn path_to_root(h: &[i32], i: usize) -> Vec<i32> {
    let mut i = i;
    let mut path = Vec::new();
    loop {
        path.push(h[i]); // note the value at index i
        // 1. Stop climbing when index i is the root.
        // >>> SOLUTION
        if i == 0 {
            break;
        }
        // <<< SOLUTION
        // 2. Move i to the index of its parent.
        // >>> SOLUTION
        i = (i - 1) / 2;
        // <<< SOLUTION
    }
    path
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, one step per level: at most 20 values for a million items.
// * i is a usize, so (i - 1) / 2 for the root is a subtraction below 0: a panic in a debug build. In a release build
//   it wraps to a huge index, and h[i] panics. Here the missing stop is found at once; in Python it is an endless
//   loop.
// * `i.checked_sub(1).map(|j| j / 2)` says "the parent, if there is one" as an Option.
// * The whole walk as an iterator: std::iter::successors(Some(i), |&i| i.checked_sub(1).map(|j| j / 2)).
// * BinaryHeap::push walks this path inside the library.
// <<< HIDE
