// ltree04 · The Deepest Node, Leftmost First
#include "gym.hpp"

int deepest_leftmost(TreeNode* root) {
    int best_val = root->val, best_depth = 0;
    vector<pair<TreeNode*, int>> todo = {{root, 0}};
    while (!todo.empty()) {
        auto [node, depth] = todo.front();
        todo.erase(todo.begin());  // moves all the other items
        if (depth > best_depth) {
            best_val = node->val;
            best_depth = depth;
        }
        if (node->left) todo.push_back({node->left, depth + 1});
        if (node->right) todo.push_back({node->right, depth + 1});
    }
    return best_val;
}
