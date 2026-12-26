// ltree07 · Nodes That Equal Everything Below Them
#include "gym.hpp"

int total(TreeNode* node) { return node ? total(node->left) + total(node->right) + node->val : 0; }

int equal_to_sum_below(TreeNode* root) {
    if (!root) return 0;
    int here = root->val == total(root->left) + total(root->right) ? 1 : 0;
    return here + equal_to_sum_below(root->left) + equal_to_sum_below(root->right);
}
