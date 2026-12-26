// alg86 · Same Tree and Subtree of Another Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// `==` on two `TreeNode*` compares addresses, not trees. Values are `int`.
#include "gym.hpp"

bool is_same_tree(TreeNode* p, TreeNode* q) {
    // >>> SOLUTION
    if (!p || !q) return p == q;  // at least one is empty: the same only if both are
    return p->val == q->val && is_same_tree(p->left, q->left) && is_same_tree(p->right, q->right);
    // <<< SOLUTION
}

bool is_subtree(TreeNode* root, TreeNode* sub) {
    // >>> SOLUTION
    if (!sub) return true;    // the empty tree is a subtree of every tree
    if (!root) return false;  // nothing left to compare with a tree that is not empty
    return is_same_tree(root, sub) || is_subtree(root->left, sub) || is_subtree(root->right, sub);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: is_same_tree O(min(n, m)); is_subtree O(n * m) in the worst case; both need O(h) stack.
// * && and || stop as soon as the result is known. This is part of the algorithm: most candidates fail at the first
//   value, and the search ends at the first match.
// * The order of the tests in is_subtree matters: with an empty root and an empty sub, the answer is true.
// * const TreeNode* for all parameters would show in the type that neither function changes the trees.
// * O(n + m): write both trees as text, with markers for missing children and a separator before each value, and search
//   with your own KMP. string::find is short to write, but its worst case is still O(n * m).
// * Hashing each subtree gives O(n + m) on average. Combine the hashes so that left and right are not exchangeable, and
//   compare the trees when the hashes agree.
// <<< HIDE
