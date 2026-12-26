// alg46 · Serialise and Deserialise a Binary Tree
#include "gym.hpp"

string serialize(TreeNode* root) {
    if (!root) return "#,";
    return to_string(root->val) + "," + serialize(root->left) + serialize(root->right);
}

TreeNode* build(string& data) {
    string token = data.substr(0, data.find(','));
    data = data.substr(token.size() + 1);
    if (token == "#") return nullptr;
    TreeNode* node = new TreeNode(stoi(token));
    node->left = build(data);
    node->right = build(data);
    return node;
}

TreeNode* deserialize(const string& data) {
    string rest = data;
    return build(rest);
}
