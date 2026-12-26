// ltree08 · The Largest All-Even Subtree
#include "gym.hpp"

bool all_even(TreeNode* node) {
    return !node || (node->val % 2 == 0 && all_even(node->left) && all_even(node->right));
}

int size_of(TreeNode* node) { return node ? 1 + size_of(node->left) + size_of(node->right) : 0; }

int largest_even_subtree(TreeNode* root) {
    if (!root) return 0;
    int here = all_even(root) ? size_of(root) : 0;
    return max({here, largest_even_subtree(root->left), largest_even_subtree(root->right)});
}
