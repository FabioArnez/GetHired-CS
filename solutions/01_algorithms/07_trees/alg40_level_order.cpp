// alg40 · Level-Order Traversal
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// `queue` (or `deque`) plays the part of `collections.deque`; `v.erase(v.begin())` on a `vector` is O(n) per call.
#include "gym.hpp"

vector<vector<int>> level_order(TreeNode* root) {
    // >>> SOLUTION
    vector<vector<int>> levels;
    queue<TreeNode*> todo;
    if (root) todo.push(root);
    while (!todo.empty()) {
        vector<int> level;
        for (int left = todo.size(); left > 0; --left) {  // the queue holds exactly one level at this point
            TreeNode* node = todo.front();
            todo.pop();
            level.push_back(node->val);
            if (node->left) todo.push(node->left);
            if (node->right) todo.push(node->right);
        }
        levels.push_back(std::move(level));
    }
    return levels;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(w) extra space for the widest level.
// * `for (int i = 0; i < todo.size(); ++i)` is the classic mistake: the size changes inside the loop. Read it once,
//   before the first push.
// * queue::pop returns nothing. Read front() first; after pop() a reference to the old front is dangling.
// * std::move(level) hands over the memory of the vector instead of copying it. level is left empty and is not used
//   again. Returning levels needs no move: the compiler builds it in place or moves it.
// * Two vectors, current and next, swapped after each level, do the same without a queue. The elements of a vector
//   lie next to each other in memory, so reading them is fast.
// <<< HIDE
