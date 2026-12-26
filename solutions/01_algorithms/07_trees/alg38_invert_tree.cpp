// alg38 · Invert a Binary Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
#include "gym.hpp"

TreeNode* invert_tree(TreeNode* root) {
    // >>> SOLUTION
    if (!root) return nullptr;
    swap(root->left, root->right);  // swaps two pointers: the subtrees stay where they are in memory
    invert_tree(root->left);
    invert_tree(root->right);
    return root;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * std::swap replaces the temporary variable. Without it, root->left = invert_tree(root->right) overwrites the left
//   pointer before it has been used, and one half of the tree is lost.
// * root itself never changes, so the results of the two calls can be ignored: the nodes are changed in place.
// * With unique_ptr<TreeNode> children the same swap works and moves ownership. That is how you would own a tree.
// * Without recursion: any traversal does it, because swapping at a node does not depend on the order of the visits.
// <<< HIDE
