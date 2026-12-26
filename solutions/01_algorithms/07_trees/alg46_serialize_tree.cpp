// alg46 · Serialise and Deserialise a Binary Tree
//
// Given in gym.hpp: `struct TreeNode { int val; TreeNode* left; TreeNode* right; };` with the constructor
// `TreeNode(int val)`. `nullptr` is the empty tree. Values are any `int`, from `INT_MIN` to `INT_MAX`.
// Create the nodes with `new`; nobody frees them here.
// The advice about `join` is for Python: `out += part` on a `string` appends in place.
#include "gym.hpp"

// >>> HIDE
// Pre-order, every token followed by a space, '#' for a missing child.
static void append_tree(const TreeNode* node, string& out) {
    if (!node) {
        out += "# ";
        return;
    }
    out += to_string(node->val);
    out += ' ';
    append_tree(node->left, out);
    append_tree(node->right, out);
}

// Reads one subtree and leaves the stream at the token behind it.
static TreeNode* read_tree(istream& in) {
    string token;
    in >> token;
    if (token == "#") return nullptr;
    auto* node = new TreeNode(stoi(token));
    node->left = read_tree(in);  // the same order as in append_tree: left, then right
    node->right = read_tree(in);
    return node;
}

// <<< HIDE
string serialize(TreeNode* root) {
    // >>> SOLUTION
    string out;
    append_tree(root, out);
    return out;
    // <<< SOLUTION
}

TreeNode* deserialize(const string& data) {
    // >>> SOLUTION
    istringstream in(data);
    return read_tree(in);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and space for both, O(h) stack.
// * One string is passed down by reference. A function that returns to_string(val) + serialize(left) + serialize(right)
//   copies the text of a node once per level above it: O(n * h).
// * Do not cut the front off the data (data = data.substr(...), or erase): each cut copies the rest, O(n^2) in total.
//   Move a position forward instead: a stream, a size_t& or an iterator&.
// * new TreeNode(value, read_tree(in), read_tree(in)) is a trap: C++ does not fix the order in which arguments are
//   evaluated, so the right child may be read first. Two statements have a fixed order.
// * stoi throws invalid_argument or out_of_range on damaged input. from_chars is faster and does not throw.
// * In production, return unique_ptr<TreeNode>: if stoi throws halfway, the nodes made so far are freed.
// <<< HIDE
