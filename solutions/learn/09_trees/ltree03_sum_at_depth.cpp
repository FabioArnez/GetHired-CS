// ltree03 · Sum of the Values at One Depth
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// The tests build the trees, so you do not need the Python helpers of the problem statement. `queue` plays the part
// of `collections.deque`: `push` adds at the back, `front` reads the first item, `pop` removes it.
#include "gym.hpp"

int sum_at_depth(TreeNode* root, int d) {
    if (root == nullptr) return 0;
    int total = 0;
    queue<pair<TreeNode*, int>> todo;
    todo.push({root, 0});    // 1. put the root in the queue, with its depth
    while (!todo.empty()) {  // 4. repeat until the queue is empty
        // 2. take a (node, depth) pair from the front.
        // >>> SOLUTION
        auto [node, depth] = todo.front();
        todo.pop();
        // === STUB
        // // TODO: your code here. Replace these three lines: `node` and `depth` come out of the queue.
        // TreeNode* node = nullptr;
        // int depth = 0;
        // throw NotImplemented();
        // <<< SOLUTION
        if (depth == d) total += node->val;  // handle the node
        // 3. add the children that exist at the back, each with its own depth.
        // >>> SOLUTION
        if (node->left) todo.push({node->left, depth + 1});
        if (node->right) todo.push({node->right, depth + 1});
        // <<< SOLUTION
    }
    return total;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(width) space for the queue.
// * pop returns nothing: read front() first. auto [node, depth] copies the pair, so it stays valid after the pop.
//   With auto& the two names would refer to memory that pop has just given up.
// * push({node->left, depth + 1}), push(make_pair(node->left, depth + 1)) and emplace(node->left, depth + 1) all add
//   the same pair.
// * queue hides a deque. A vector has no cheap way to remove its first item: erase(begin()) moves all the others.
// * You can leave out the null checks before the push if you skip a null node right after the pop. Then the queue
//   holds the missing children too, about twice as many entries.
// <<< HIDE
