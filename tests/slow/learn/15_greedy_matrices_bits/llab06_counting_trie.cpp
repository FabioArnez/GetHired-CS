// llab06 · Build a Counting Trie
#include "gym.hpp"

struct Node {
    map<char, unique_ptr<Node>> children;
    int ends = 0;
};

// Keeps no numbers besides `ends`: every other answer comes from a walk over the tree.
class CountingTrie {
public:
    void add(const string& word) {
        if (word.empty()) throw invalid_argument("the empty string is not a word");
        Node* node = &root;
        for (char ch : word) {
            auto& child = node->children[ch];
            if (!child) child = make_unique<Node>();
            node = child.get();
        }
        ++node->ends;
    }

    int count(const string& word) const {
        const Node* node = walk(word);
        return node ? node->ends : 0;
    }

    int count_prefix(const string& prefix) const {
        const Node* node = walk(prefix);
        return node ? words_in(*node) : 0;
    }

    bool remove(const string& word) {
        if (count(word) == 0) return false;
        take(root, word, 0);
        return true;
    }

    int node_count() const { return nodes_in(root); }

    vector<string> complete(const string& prefix) const {
        vector<string> all, words;
        collect(root, "", all);  // every word of the trie
        for (const string& word : all)
            if (word.starts_with(prefix)) words.push_back(word);
        return words;
    }

private:
    Node root;

    const Node* walk(const string& text) const {
        const Node* node = &root;
        for (char ch : text) {
            auto child = node->children.find(ch);
            if (child == node->children.end()) return nullptr;
            node = child->second.get();
        }
        return node;
    }

    static void take(Node& node, const string& word, size_t i) {
        if (i == word.size()) {
            --node.ends;
            return;
        }
        auto child = node.children.find(word[i]);
        take(*child->second, word, i + 1);
        if (child->second->ends == 0 && child->second->children.empty()) node.children.erase(child);
    }

    static int words_in(const Node& node) {
        int sum = node.ends;
        for (const auto& [ch, child] : node.children) sum += words_in(*child);
        return sum;
    }

    static int nodes_in(const Node& node) {
        int sum = 1;
        for (const auto& [ch, child] : node.children) sum += nodes_in(*child);
        return sum;
    }

    static void collect(const Node& node, const string& word, vector<string>& words) {
        if (node.ends > 0) words.push_back(word);
        for (const auto& [ch, child] : node.children) collect(*child, word + ch, words);
    }
};
