// ltree07 · Nodes That Equal Everything Below Them
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
// C++ has no `nonlocal`: the record travels as a reference, `int& found`, and all the calls change the same variable.
#include "gym.hpp"

// Returns the sum of all the values in the subtree of `node`.
static int total(TreeNode* node, int& found) {
    if (node == nullptr) return 0;        // 1. empty tree
    int left = total(node->left, found);  // 2. ask both subtrees
    int right = total(node->right, found);
    // 3. record: if this node is equal to the sum of everything below it, count it in `found`.
    // >>> SOLUTION
    if (node->val == left + right) ++found;
    // <<< SOLUTION
    // 4. return what the parent needs.
    // >>> SOLUTION
    return left + right + node->val;
    // <<< SOLUTION
}

int equal_to_sum_below(TreeNode* root) {
    int found = 0;  // the record: how many nodes have passed the check so far
    total(root, found);
    return found;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * int found without the & gives every call a counter of its own, and the function returns 0 for every tree. The
//   compiler does not warn.
// * Two statements for left and right fix the order of the two calls. In total(node->left, found) + total(node->right,
//   found) the order is open. It makes no difference to a count, but it would to a list of the nodes found.
// * Without a changed argument: return pair<int, int>{sum, count}, and read it with auto [sum, count] = total(..).
// * A global counter keeps its value for the next tree. That is the bug that the test with several calls looks for.
// <<< HIDE
