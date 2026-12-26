// alg42 · Validate a Binary Search Tree
//
// Given in gym.hpp: struct TreeNode { int val; TreeNode* left; TreeNode* right; };
// Values use the whole range of `int`, including `INT_MIN` and `INT_MAX`.
#include "gym.hpp"

// >>> HIDE
// True if every value of the subtree lies strictly between lo and hi, and the subtree is a BST.
static bool inside(const TreeNode* node, long long lo, long long hi) {
    if (!node) return true;
    if (node->val <= lo || node->val >= hi) return false;
    return inside(node->left, lo, node->val) && inside(node->right, node->val, hi);
}

// <<< HIDE
bool is_valid_bst(TreeNode* root) {
    // >>> SOLUTION
    return inside(root, LLONG_MIN, LLONG_MAX);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * The bounds are long long because no int is smaller than INT_MIN: with int bounds, a tree holding only INT_MIN
//   would be refused. Passing pointers to the bounding nodes (nullptr = no bound) avoids the wider type.
// * The other solution: an in-order walk must give strictly increasing values. Keep a pointer to the previous node.
// <<< HIDE
