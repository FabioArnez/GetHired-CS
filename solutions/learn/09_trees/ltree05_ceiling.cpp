// ltree05 · Ceiling in a Search Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement. `None` is `nullopt`
// here: the function returns an `optional<int>`. The test on a large tree measures the time, because it cannot count
// what a compiled program reads.
#include "gym.hpp"

optional<int> ceiling(TreeNode* root, int x) {
    optional<int> best;        // the best candidate so far: empty at first
    TreeNode* node = root;     // 1. start at the root
    while (node != nullptr) {  // 4. stop at nullptr
        if (node->val >= x) {  // 2. compare
            // 3a. node->val is a candidate. Remember it, then go to the side where a better one could be.
            // >>> SOLUTION
            best = node->val;
            node = node->left;
            // <<< SOLUTION
        } else {
            // 3b. node->val is too small. Go to the side that is not ruled out.
            // >>> SOLUTION
            node = node->right;
            // <<< SOLUTION
        }
    }
    return best;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(height) time, O(1) space.
// * This is lower_bound(x) of a set or a map: the first key that is not less than x, in O(log n) because those trees
//   are balanced. It returns end() where this function returns nullopt.
// * Use the member function: s.lower_bound(x). The free function lower_bound(s.begin(), s.end(), x) works on a set
//   too, but it needs O(n) steps there, because it cannot jump into the middle of a tree.
// * best = node->val stores an int in the optional. The caller asks if (best) or best.has_value() before reading
//   *best.
// * node = node->left moves a local pointer. The parameter root would do as well: it is a copy of the caller's
//   pointer.
// <<< HIDE
