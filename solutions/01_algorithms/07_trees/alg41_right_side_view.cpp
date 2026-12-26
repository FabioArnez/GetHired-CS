// alg41 · Right Side View
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
#include "gym.hpp"

vector<int> right_side_view(TreeNode* root) {
    // >>> SOLUTION
    vector<int> view;
    queue<TreeNode*> todo;
    if (root) todo.push(root);
    while (!todo.empty()) {
        view.push_back(todo.back()->val);  // the queue holds one full level, from left to right
        for (int left = todo.size(); left > 0; --left) {  // replace it by the next level
            TreeNode* node = todo.front();
            todo.pop();
            if (node->left) todo.push(node->left);
            if (node->right) todo.push(node->right);
        }
    }
    return view;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(w) extra space for the widest level.
// * std::queue also has back(), the element added last. At the start of a round, that is the right-most node.
// * front() and back() on an empty queue are undefined behaviour, so the root is pushed only if it exists.
// * The DFS version is shorter: visit the right child first, and store the value when depth == view.size(). Compare it
//   as ssize(view), or keep depth as size_t: a signed and an unsigned number in one comparison is a common warning.
// * DFS needs O(h) stack, BFS O(w) memory. A chain is bad for the first, a full tree for the second.
// <<< HIDE
