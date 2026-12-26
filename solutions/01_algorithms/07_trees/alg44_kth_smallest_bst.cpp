// alg44 · k-th Smallest Element in a BST
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`.
// C++ has no recursion limit like Python: recursion that is too deep crashes the program. Use an explicit stack.
#include "gym.hpp"

int kth_smallest(TreeNode* root, int k) {
    // >>> SOLUTION
    stack<TreeNode*> path;  // nodes whose left side is being visited; their own value is still to come
    TreeNode* node = root;
    while (true) {
        for (; node; node = node->left) path.push(node);  // as far left as possible
        node = path.top();                                // the next value in sorted order
        path.pop();
        if (--k == 0) return node->val;
        node = node->right;
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(h + k) time, O(h) extra space.
// * top() on an empty stack is undefined behaviour. It cannot happen here because k is at most the number of nodes; if
//   the caller may be wrong, loop while (node || !path.empty()) and throw out_of_range afterwards.
// * k is passed by value, so counting it down does not change the caller's variable.
// * std::stack uses a deque inside. stack<TreeNode*, vector<TreeNode*>> is often a little faster.
// * The same loop, cut into hasNext and next with the stack as a member, is a BST iterator. std::map walks its keys in
//   order in the same way, but with parent pointers instead of a stack.
// * Many queries on a tree that changes: store the size of the subtree in each node and descend in O(h).
// <<< HIDE
