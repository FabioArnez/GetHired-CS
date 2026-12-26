// alg41 · Right Side View
#include "gym.hpp"

vector<int> right_side_view(TreeNode* root) {
    vector<int> view;
    vector<TreeNode*> todo;
    if (root) todo.push_back(root);
    while (!todo.empty()) {
        view.push_back(todo.back()->val);
        for (int left = todo.size(); left > 0; --left) {
            TreeNode* node = todo.front();
            todo.erase(todo.begin());
            if (node->left) todo.push_back(node->left);
            if (node->right) todo.push_back(node->right);
        }
    }
    return view;
}
