// ldp03 · Ways to Pack a Rucksack
//
// The counts need more than 32 bits, so they are `long long`. The tests stay below 2^63.
#include "gym.hpp"

long long count_packings(const vector<int>& weights, int room) {
    // 1. what a cell means: ways[c] is the number of ways to choose among the items handled so far
    //    so that the chosen ones weigh at most c kilograms together.
    vector<long long> ways;  // still empty
    // 3. where it starts: make `ways` the row for "no item handled yet", with one cell for every
    //    capacity from 0 to room.
    // >>> SOLUTION
    ways.assign(room + 1, 1);  // with no items there is one way for every capacity: choose nothing
    // <<< SOLUTION
    for (int w : weights) {  // one item after the other
        // 2. which cells it needs, and 4. the order: for every capacity c that the item fits into, combine
        //    "leave it" (the count the cell holds) with "take it" (the count of the cell w places to the
        //    left, as it was before this item). Walk the capacities in the direction that keeps it so.
        // >>> SOLUTION
        for (int c = room; c >= w; --c) ways[c] += ways[c - w];  // downwards: ways[c - w] is without this item yet
        // <<< SOLUTION
    }
    return ways[room];  // 5. where the answer is: all items, the full capacity
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * room) time, O(room) space.
// * Counts can double with every item, so they leave an int after about 30 items and a long long after about 60. The
//   overflow of a signed number gives no error, only a wrong and often negative count. Say this before you choose the
//   type.
// * Many problems ask for the count modulo 1'000'000'007 for this reason. Then take the remainder after every
//   addition.
// * Keep c an int. With size_t, `c >= w` compares numbers with and without a sign, and a loop down to 0 never ends.
// * assign(count, value) gives the vector a new size and one value in every cell.
// <<< HIDE
