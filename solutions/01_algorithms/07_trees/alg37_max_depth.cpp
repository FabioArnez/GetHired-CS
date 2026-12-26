// alg37 · Maximum Depth of a Binary Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
#include "gym.hpp"

int max_depth(TreeNode* root) {
    // >>> SOLUTION
    if (!root) return 0;  // base case: an empty subtree contributes no nodes
    return 1 + max(max_depth(root->left), max_depth(root->right));  // this node + the deeper side
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(h) stack.
// * C++ has no recursion limit and no exception for it: when the stack is full (often 8 MB on the main thread, less on
//   others), the program crashes. Depth 500 is harmless; for a chain of 10^6 nodes, use an explicit stack or BFS.
// * std::max needs two arguments of the same type: max(1, some_long) does not compile, max<long>(1, some_long) does.
// * const TreeNode* in the signature would promise that the tree is only read. Worth doing, or at least saying.
// * Without recursion: BFS with a queue, one round of the outer loop per level, and count the rounds.
// <<< HIDE
