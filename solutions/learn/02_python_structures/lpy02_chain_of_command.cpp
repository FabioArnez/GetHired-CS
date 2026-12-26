// lpy02 · Chain of Command
#include "gym.hpp"

vector<int> chain_of_command(const vector<int>& boss, int start) {
    // >>> SOLUTION
    vector<int> chain;
    for (int person = start; person != -1; person = boss[person]) {
        chain.push_back(person);  // collect at the end: O(1). insert at begin() would shift the whole chain
    }
    reverse(chain.begin(), chain.end());  // reverse once, O(k): the walk found the chain bottom-up
    return chain;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(k) time and O(k) space for a chain of k people.
// * reverse from <algorithm> works in place and returns nothing. vector<int>(chain.rbegin(), chain.rend()) is a
//   reversed copy.
// * boss[-1] is undefined behaviour in C++, and not the last element as in Python. The loop must stop at -1 before it
//   reads.
// * A deque has push_front in O(1), so it needs no reverse. But the function returns a vector, so you would copy it.
// * A recursion over 10^6 people may need more memory than the stack has (often 8 MB). The loop needs none.
// <<< HIDE
