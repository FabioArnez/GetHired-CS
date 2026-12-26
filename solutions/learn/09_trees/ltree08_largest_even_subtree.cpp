// ltree08 · The Largest All-Even Subtree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
// The test on a long path measures the time, because it cannot count what a compiled program reads.
#include "gym.hpp"

// >>> HIDE
// The number of nodes in the subtree of `node` if all its values are even, and -1 otherwise.
static int even_size(const TreeNode* node, int& best) {
    if (!node) return 0;                     // 1. empty tree: no nodes, and nothing odd in it
    int left = even_size(node->left, best);  // 2. ask both subtrees, whatever this node holds
    int right = even_size(node->right, best);
    if (left == -1 || right == -1 || node->val % 2 != 0) return -1;  // spoils every subtree above it as well
    int size = left + right + 1;
    best = max(best, size);  // 3. record
    return size;             // 4. return what the parent needs
}

// <<< HIDE
int largest_even_subtree(TreeNode* root) {
    // >>> SOLUTION
    int best = 0;  // the size of the largest all-even subtree seen so far
    even_size(root, best);
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(height) space for the waiting calls.
// * -3 % 2 is -1 in C++, not 1. So val % 2 == 1 misses the negative odd numbers, and val % 2 != 0 finds them all.
// * Do not write if (even_size(node->left, best) == -1 || even_size(node->right, best) == -1) return -1; because ||
//   skips the second call when the first one says -1. The best subtree may lie on the right.
// * The marker -1 can be replaced by optional<int>: nullopt means "something odd in there". It says more, and it
//   cannot be added to a size by mistake.
// * The helper is static: visible in this file only. In a class (as on LeetCode) it would be a private member
//   function, and best could be a member that is set back to 0 at the start of each call.
// <<< HIDE
