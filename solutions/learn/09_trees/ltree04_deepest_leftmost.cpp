// ltree04 · The Deepest Node, Leftmost First
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement.
// `queue` (or `deque`) plays the part of `collections.deque`; `v.erase(v.begin())` on a `vector` is O(n) per call.
#include "gym.hpp"

int deepest_leftmost(TreeNode* root) {
    // >>> SOLUTION
    int best_val = root->val, best_depth = 0;
    queue<pair<TreeNode*, int>> todo;
    todo.push({root, 0});
    while (!todo.empty()) {
        auto [node, depth] = todo.front();
        todo.pop();
        if (depth > best_depth) {  // the first node to come out at a new depth is the leftmost one of that level
            best_val = node->val;
            best_depth = depth;
        }
        if (node->left) todo.push({node->left, depth + 1});
        if (node->right) todo.push({node->right, depth + 1});
    }
    return best_val;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(width) space for the queue.
// * If every round of the outer loop handles one whole level (read todo.size() first, then take that many nodes), the
//   queue holds plain TreeNode* and no depths: the answer is todo.front()->val at the start of the last round.
// * Shorter still: push the right child before the left one, and return the value of the last node that comes out.
// * Two vectors, one for this level and one for the next, do it without a queue: next.clear(), fill it, swap(level,
//   next). Both keep their memory, and their elements lie next to each other.
// * The tree is not empty here. If it might be, the return type becomes optional<int>: no int is free for "no answer".
// <<< HIDE
