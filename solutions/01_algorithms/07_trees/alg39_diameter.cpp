// alg39 · Diameter of a Binary Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
#include "gym.hpp"

// >>> HIDE
// Returns the height of the subtree in nodes, and raises `best` to the longest path (in edges) that bends inside it.
static int height(const TreeNode* node, int& best) {
    if (!node) return 0;
    int left = height(node->left, best);
    int right = height(node->right, best);
    best = max(best, left + right);  // the path that has its highest point at this node
    return 1 + max(left, right);     // the parent can only continue one of the two sides
}

// <<< HIDE
int diameter(TreeNode* root) {
    // >>> SOLUTION
    int best = 0;
    height(root, best);
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * `best` travels as int&. By value, every call would change its own copy and the answer would be 0. A global variable
//   also works once, and then keeps the old value for the next tree.
// * Returning pair<int, int> (height, best) avoids the changed argument: auto [h, d] = ... at each node.
// * A lambda cannot call itself by name. In C++20, use a function (as here) or function<int(TreeNode*)>, which costs an
//   indirect call each time. C++23 allows a lambda with an explicit `this auto self` parameter.
// * static keeps the helper private to this file.
// <<< HIDE
