// alg45 · Vertical Order Traversal
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };`. `nullptr` is the empty tree.
// `<` on a `pair`, `tuple` or `array` compares element by element, like tuples in Python.
#include "gym.hpp"

// >>> HIDE
static void collect(const TreeNode* node, int row, int col, vector<tuple<int, int, int>>& cells) {
    if (!node) return;
    cells.emplace_back(col, row, node->val);
    collect(node->left, row + 1, col - 1, cells);
    collect(node->right, row + 1, col + 1, cells);
}

// <<< HIDE
vector<vector<int>> vertical_order(TreeNode* root) {
    // >>> SOLUTION
    vector<tuple<int, int, int>> cells;  // (column, row, value): the required order is the order of these tuples
    collect(root, 0, 0, cells);
    sort(cells.begin(), cells.end());

    vector<vector<int>> columns;
    int last_col = 0;
    for (auto [col, row, val] : cells) {
        if (columns.empty() || col != last_col) columns.emplace_back();  // a new column starts here
        columns.back().push_back(val);
        last_col = col;
    }
    return columns;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time, O(n) extra space, plus O(h) stack.
// * The order of the fields does the work: no comparator is needed. A struct with
//   auto operator<=>(const Cell&) const = default; gives the same order and has readable names.
// * map<int, vector<pair<int, int>>> (column -> cells) is the common alternative: the keys come out sorted, but every
//   column still has to be sorted, and each insertion costs O(log columns).
// * unordered_map has no order at all. With it, also keep the smallest and the largest column.
// * std::sort is not stable. Here that is invisible, because equal tuples are identical.
// * Columns can be negative: they cannot be used as an index without an offset.
// <<< HIDE
