// ltree06 · Sum of the Values in a Range
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
// The test on a large tree measures the time, because it cannot count what a compiled program reads.
#include "gym.hpp"

int range_sum(TreeNode* root, int lo, int hi) {
    // >>> SOLUTION
    if (!root) return 0;                                     // empty tree
    if (root->val < lo) return range_sum(root->right, lo, hi);  // the node and its left subtree are below the range
    if (root->val > hi) return range_sum(root->left, lo, hi);   // the node and its right subtree are above it
    return root->val + range_sum(root->left, lo, hi) + range_sum(root->right, lo, hi);  // in the range: ask both
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(height + k) time for k values in the range, O(height) space.
// * An int is enough for the tests. 10^5 values of up to 10^9 add up to 10^14: ask for the limits, and return long
//   long if the sum can be that large. The recursion then has to add in long long too, not only the last line.
// * With a set<int> the same sum is a loop from s.lower_bound(lo) to s.upper_bound(hi): O(log n + k).
// * The two early returns are tail calls: nothing is left to do after them. The compiler may turn them into a jump,
//   but the language does not promise it.
// * Without recursion: a stack<TreeNode*>, and push only the children that can hold a value of the range.
// <<< HIDE
