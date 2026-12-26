// ltree06 · Sum of the Values in a Range
#include "gym.hpp"

int range_sum(TreeNode* root, int lo, int hi) {
    if (!root) return 0;
    int here = lo <= root->val && root->val <= hi ? root->val : 0;
    return here + range_sum(root->left, lo, hi) + range_sum(root->right, lo, hi);
}
