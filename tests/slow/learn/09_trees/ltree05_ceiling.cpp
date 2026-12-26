// ltree05 · Ceiling in a Search Tree
#include "gym.hpp"

// Asks every node, as in a tree without any order.
optional<int> ceiling(TreeNode* root, int x) {
    if (!root) return nullopt;
    optional<int> best;
    if (root->val >= x) best = root->val;
    for (auto found : {ceiling(root->left, x), ceiling(root->right, x)})
        if (found && (!best || *found < *best)) best = found;
    return best;
}
