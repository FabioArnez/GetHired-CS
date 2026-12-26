// lrec02 · How Deep Is the Nesting?
//
// A `Vec<i32>` cannot hold lists, so an item has a type of its own: `Item` is either a `Number` or a `List` of items.
// **Write `depth_of`**: it is what the problem calls `nesting_depth`. The function `nesting_depth` at the end is
// given. The tests call it, and it calls yours.

pub enum Item {
    Number(i32),
    List(Vec<Item>),
}

pub fn depth_of(items: &[Item]) -> i32 {
    // >>> SOLUTION
    let mut deepest_inside = 0; // depth of the deepest list inside this one; 0 when there is none
    for item in items {
        // the loop goes across this list, the recursion goes down: trust the promise for the inner list
        if let Item::List(inner) = item {
            deepest_inside = deepest_inside.max(depth_of(inner));
        }
    }
    1 + deepest_inside // one step: this list is one level around the deepest one inside it
    // <<< SOLUTION
}

/// Given: builds the items from what the tests send, a table of flat lists. An entry (true, k) stands for the list in
/// row k, and row 0 is the outer list. A row names only rows below it, so the last row is built first.
pub fn nesting_depth(table: &[Vec<(bool, i32)>]) -> i32 {
    let mut built: Vec<Vec<Item>> = table.iter().map(|_| Vec::new()).collect();
    for (row, entries) in table.iter().enumerate().rev() {
        for &(is_list, number) in entries {
            let item = if is_list {
                Item::List(std::mem::take(&mut built[number as usize]))
            } else {
                Item::Number(number)
            };
            built[row].push(item);
        }
    }
    depth_of(&built[0])
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total integers and lists) time; the stack is as deep as the nesting, at most 200 frames.
// * An enum is the natural type for "either a number or a list". `if let` is enough here, because only one of the two
//   kinds matters. With `match`, the compiler would check that no kind is forgotten.
// * The Vec stores its elements on the heap, so Item has a fixed size. `List(Item)` would be error E0072, a recursive
//   type of infinite size, and `List(Box<Item>)` would be right again.
// * depth_of borrows: `&[Item]`. With a Vec<Item> as the parameter, the call would take the list away from its owner,
//   or need a clone on every level.
// * As a chain: items.iter().map(|item| match item { Item::Number(_) => 0, Item::List(inner) => depth_of(inner) })
//   .max().unwrap_or(0) + 1. The unwrap_or is the empty list.
// <<< HIDE
