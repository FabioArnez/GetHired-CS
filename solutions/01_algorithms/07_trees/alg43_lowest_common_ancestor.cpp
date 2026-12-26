// alg43 · Lowest Common Ancestor
//
// Given in gym.hpp: struct TreeNode { int val; TreeNode* left; TreeNode* right; };
// p and q point into the tree: compare pointers, not values.
#include "gym.hpp"

TreeNode* lowest_common_ancestor(TreeNode* root, TreeNode* p, TreeNode* q) {
    // >>> SOLUTION
    if (root == nullptr || root == p || root == q) return root;
    TreeNode* left = lowest_common_ancestor(root->left, p, q);
    TreeNode* right = lowest_common_ancestor(root->right, p, q);
    if (left && right) return root;  // p and q are on different sides: their paths split here
    return left ? left : right;      // pass up whatever was found (maybe nullptr)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * == on pointers compares identity, which is what you want; == on the values breaks as soon as values repeat.
// * A pointer in an if means "is not null".
// <<< HIDE
