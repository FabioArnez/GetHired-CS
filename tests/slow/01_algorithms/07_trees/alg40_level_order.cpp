// alg40 · Level-Order Traversal
#include "gym.hpp"

vector<vector<int>> level_order(TreeNode* root) {
    vector<vector<int>> levels;
    vector<TreeNode*> todo;
    if (root) todo.push_back(root);
    while (!todo.empty()) {
        vector<int> level;
        for (int left = todo.size(); left > 0; --left) {
            TreeNode* node = todo.front();
            todo.erase(todo.begin());
            level.push_back(node->val);
            if (node->left) todo.push_back(node->left);
            if (node->right) todo.push_back(node->right);
        }
        levels.push_back(level);
    }
    return levels;
}
