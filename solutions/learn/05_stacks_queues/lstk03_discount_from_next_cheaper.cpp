// lstk03 · A Discount From the Next Cheaper Item
#include "gym.hpp"

vector<int> final_prices(const vector<int>& prices) {
    vector<int> final_price = prices;  // 4. what is left on the stack at the end has no answer: it keeps its full price
    vector<int> stack;  // positions of the items that still wait for a price that is the same or lower
    for (int j = 0; j < ssize(prices); ++j) {  // 1. walk the input once
        int x = prices[j];
        // 2. Answer the waiting items: while the item on top of the stack costs x or more, pop its position
        //    and take x off the price that its customer pays.
        // >>> SOLUTION
        while (!stack.empty() && prices[stack.back()] >= x) {
            final_price[stack.back()] -= x;
            stack.pop_back();
        }
        // <<< SOLUTION
        // 3. Then wait yourself: item j now waits for its own discount.
        // >>> SOLUTION
        stack.push_back(j);
        // <<< SOLUTION
    }
    return final_price;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because each position is pushed once and popped at most once. O(n) space.
// * !stack.empty() must be the first part of the condition. back() on an empty vector is undefined behaviour, and it
//   often returns an old value instead of crashing.
// * stack<int> works too, with top(), pop() and push(). A vector can also be printed and walked through, which helps
//   when you explain your code. A variable called stack hides the type of that name: then the type is std::stack.
// * final_price is a copy that the function owns, so the answer can be written over it. prices stays unchanged.
// <<< HIDE
