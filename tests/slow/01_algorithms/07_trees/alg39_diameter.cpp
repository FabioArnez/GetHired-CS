// alg39 · Diameter of a Binary Tree
#include "gym.hpp"

int height(const TreeNode* node) {
    return node ? 1 + max(height(node->left), height(node->right)) : 0;
}

int diameter(TreeNode* root) {
    if (!root) return 0;
    return max({height(root->left) + height(root->right), diameter(root->left), diameter(root->right)});
}
