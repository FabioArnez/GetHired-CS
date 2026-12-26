// alg78 · Implement a Trie
#include "gym.hpp"

class Trie {
public:
    void insert(const string& word) {
        // >>> SOLUTION
        Node* node = &root;
        for (char c : word) {
            auto& child = node->children[c - 'a'];
            if (!child) child = make_unique<Node>();
            node = child.get();
        }
        node->is_word = true;  // mark the end; the path alone only says "prefix"
        // <<< SOLUTION
    }

    bool search(const string& word) const {
        // >>> SOLUTION
        const Node* node = walk(word);
        return node && node->is_word;
        // <<< SOLUTION
    }

    bool starts_with(const string& prefix) const {
        // >>> SOLUTION
        return walk(prefix) != nullptr;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    struct Node {
        array<unique_ptr<Node>, 26> children;  // one slot per letter, all empty at first
        bool is_word = false;
    };
    Node root;  // the node for the empty prefix

    // The node for prefix s, or nullptr if no inserted word starts with s.
    const Node* walk(const string& s) const {
        const Node* node = &root;
        for (char c : s) {
            node = node->children[c - 'a'].get();
            if (!node) return nullptr;
        }
        return node;
    }
    // === STUB
    // // TODO: the state you need (a node type and the root)
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Complexity: O(L) per operation. Memory: one node per letter that is not shared, 26 pointers each.
// * unique_ptr says that a node owns its children, so the whole trie is freed with the root. Plain pointers walk
//   along it: they look, they do not own.
// * With new and raw pointers you would also need a destructor.
// * For a larger alphabet, use unordered_map<char, unique_ptr<Node>>: less memory for sparse nodes, but slower.
// <<< HIDE
