// ltree02 · Every Parent Is the Sum of Its Children
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
#include "gym.hpp"

bool children_add_up(TreeNode* root) {
    // >>> SOLUTION
    if (!root) return true;                        // 1. empty tree: nothing in it breaks the rule
    if (!root->left && !root->right) return true;  // a leaf has no children to add up
    int below = 0;
    if (root->left) below += root->left->val;  // look at a child's value only when the child exists
    if (root->right) below += root->right->val;
    // 2. ask both subtrees, 3. combine: this node is right and so is everything below it
    return root->val == below && children_add_up(root->left) && children_add_up(root->right);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls. && stops at the first false.
// * root->left->val with a missing left child reads through a null pointer. That is undefined behaviour and not an
//   exception that you could catch: usually the program crashes, here the gym stops it.
// * && between bools stops early, & does not: with & every subtree would be asked, whatever the node says.
// * The sum of two int values can overflow. With values near the limits, compute it as (long long)a + b.
// <<< HIDE
