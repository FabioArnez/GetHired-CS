// alg20 · Min Stack
#include "gym.hpp"

class MinStack {
public:
    void push(int x) {
        // >>> SOLUTION
        items.push_back({x, items.empty() ? x : min(x, items.back().second)});
        // <<< SOLUTION
    }

    int pop() {
        // >>> SOLUTION
        int x = items.back().first;
        items.pop_back();  // the entry below still stores the older minimum
        return x;
        // <<< SOLUTION
    }

    int top() const {
        // >>> SOLUTION
        return items.back().first;
        // <<< SOLUTION
    }

    int get_min() const {
        // >>> SOLUTION
        return items.back().second;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    vector<pair<int, int>> items;  // (value, minimum of this value and everything below it)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per operation (push is amortised: the vector sometimes grows), O(n) space.
// * pop_back returns nothing, so read back() first. std::stack works the same way: top(), then pop().
// * back() on an empty vector is undefined behaviour, not an exception. Here the problem rules it out.
// * No constructor is needed: the vector starts empty.
// <<< HIDE
