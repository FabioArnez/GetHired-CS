// lrec02 · How Deep Is the Nesting?
//
// A `vector<int>` cannot hold lists, so an item has a type of its own: `Item`. If `is_list` is true, the item is a
// list and `items` holds what is in it. Otherwise it is the integer `number`. **Write `depth_of`**: it is what the
// problem calls `nesting_depth`. The function `nesting_depth` at the end is given. The tests call it, and it calls
// yours.
#include "gym.hpp"

struct Item {
    bool is_list;
    int number;
    vector<Item> items;
};

int depth_of(const vector<Item>& items) {
    // >>> SOLUTION
    int deepest_inside = 0;          // depth of the deepest list inside this one; 0 when there is none
    for (const Item& item : items) {  // the loop goes across this list
        if (item.is_list) {
            // the recursion goes down: trust the promise for the inner list
            deepest_inside = max(deepest_inside, depth_of(item.items));
        }
    }
    return 1 + deepest_inside;  // one step: this list is one level around the deepest one inside it
    // <<< SOLUTION
}

// Given: builds the items from what the tests send, a table of flat lists. An entry (true, k) stands for the list in
// row k, and row 0 is the outer list. A row names only rows below it, so the last row is built first.
int nesting_depth(const vector<vector<pair<bool, int>>>& table) {
    vector<vector<Item>> built(table.size());
    for (int row = ssize(table) - 1; row >= 0; --row) {
        for (auto [is_list, number] : table[row]) {
            if (is_list) built[row].push_back({true, 0, std::move(built[number])});
            else built[row].push_back({false, number, {}});
        }
    }
    return depth_of(built[0]);
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total integers and lists) time; the stack is as deep as the nesting, at most 200 frames.
// * `const Item&` in the loop matters: `for (Item item : items)` copies every inner list with everything in it, on
//   every level again.
// * A struct may hold a vector of its own type, because a vector stores its elements elsewhere. A field `Item inner;`
//   would need an infinite size, and does not compile.
// * Do not call depth_of twice for the same list, as in `if (depth_of(x) > best) best = depth_of(x);`. Each level
//   then doubles the work: 2^200 calls for 200 levels.
// * variant<int, vector<Item>> is the modern form of "either a number or a list": holds_alternative asks which one it
//   is. LeetCode hides the same thing behind a class, NestedInteger, with isInteger(), getInteger() and getList().
// <<< HIDE
