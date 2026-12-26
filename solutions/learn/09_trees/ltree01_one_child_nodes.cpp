// ltree01 · Nodes With Exactly One Child
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
#include "gym.hpp"

int one_child_nodes(TreeNode* root) {
    // 1. empty tree: what is the answer for nullptr?
    if (root == nullptr) {
        // >>> SOLUTION
        return 0;
        // <<< SOLUTION
    }
    // 2. ask both subtrees
    int left = one_child_nodes(root->left);
    int right = one_child_nodes(root->right);
    // 3. combine with the node itself: add 1 if this node has exactly one child.
    // >>> SOLUTION
    int here = (root->left == nullptr) != (root->right == nullptr) ? 1 : 0;
    return left + right + here;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * The brackets around the two comparisons are needed: == and != have the same precedence and group from the left.
// * A pointer counts as true when it is not null, so !root->left != !root->right asks the same. Comparing the pointers
//   directly, root->left != root->right, is wrong: it is also true for a node with two children.
// * A bool turns into 0 or 1 in an addition: left + right + (a != b) works without the ?: operator.
// * The function only reads, so const TreeNode* would be the better parameter type. Interview sites leave it out.
// <<< HIDE
