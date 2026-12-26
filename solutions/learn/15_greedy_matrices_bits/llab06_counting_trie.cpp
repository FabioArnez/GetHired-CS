// llab06 · Build a Counting Trie
//
// What differs from the text of the exercise:
// * `children` is a `map` that holds a `unique_ptr` to each child: a node owns the nodes below it.
// * `add("")` throws `invalid_argument("...")` where the text says ValueError.
// * The tests cannot see how often you read `children`. They measure the time on a large trie instead.
#include "gym.hpp"

// One node of the trie. It stands for one prefix: the letters on the way from the root down to it.
struct Node {
    map<char, unique_ptr<Node>> children;  // letter -> the node for this node's prefix followed by that letter
    int ends = 0;                          // how many added words end exactly here
    int passes = 0;                        // how many added words start with this node's prefix (step 2)
};

class CountingTrie {
public:
    // --- step 1 (and step 3: the number of nodes)
    CountingTrie() {
        // >>> SOLUTION
        nodes = 1;  // the root: it is a member, so it exists already
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: passes; step 3: the number of nodes)
    void add(const string& word) {
        // >>> SOLUTION
        if (word.empty()) throw invalid_argument("the empty string is not a word");
        Node* node = &root;
        ++node->passes;
        for (char ch : word) {
            auto& child = node->children[ch];  // makes an empty pointer if the letter is new
            if (!child) {
                child = make_unique<Node>();
                ++nodes;
            }
            node = child.get();
            ++node->passes;  // this word starts with the prefix of every node on its way
        }
        ++node->ends;  // the mark that tells a word from a mere prefix
        // <<< SOLUTION
    }

    int count(const string& word) const {
        // >>> SOLUTION
        const Node* node = walk(word);
        return node ? node->ends : 0;  // the root's `ends` is always 0, so count("") is 0
        // <<< SOLUTION
    }

    // --- step 2
    int count_prefix(const string& prefix) const {
        // >>> SOLUTION
        const Node* node = walk(prefix);
        return node ? node->passes : 0;
        // <<< SOLUTION
    }

    // --- step 3
    bool remove(const string& word) {
        // >>> SOLUTION
        if (count(word) == 0) return false;  // look before changing anything: a failed remove leaves no trace
        Node* node = &root;
        --node->passes;
        for (size_t i = 0; i < word.size(); ++i) {
            auto child = node->children.find(word[i]);  // it is there: count has just walked this way
            if (--child->second->passes == 0) {  // only this copy used the child: only the rest of this word is below
                node->children.erase(child);     // frees the child and everything below it
                nodes -= int(word.size() - i);   // the child and one node for every letter after it
                return true;
            }
            node = child->second.get();
        }
        --node->ends;
        return true;
        // <<< SOLUTION
    }

    int node_count() const {
        // >>> SOLUTION
        return nodes;
        // <<< SOLUTION
    }

    // --- step 4
    vector<string> complete(const string& prefix) const {
        // >>> SOLUTION
        vector<string> words;
        string word = prefix;
        if (const Node* start = walk(prefix)) collect(*start, word, words);
        return words;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    Node root;  // the empty prefix: every word passes through it
    int nodes;  // the number of nodes, so that node_count() is O(1)

    // The node that stands for `text`, or nullptr if no added word starts with it.
    const Node* walk(const string& text) const {
        const Node* node = &root;
        for (char ch : text) {
            auto child = node->children.find(ch);
            if (child == node->children.end()) return nullptr;
            node = child->second.get();
        }
        return node;
    }

    // Append every word at or below `node`: the node's own word first, then its children by letter.
    static void collect(const Node& node, string& word, vector<string>& words) {
        if (node.ends > 0) words.push_back(word);
        for (const auto& [ch, child] : node.children) {  // a map is walked in the order of its keys
            word.push_back(ch);
            collect(*child, word, words);
            word.pop_back();
        }
    }
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Costs: add, count, count_prefix and remove take one step per letter, however many words the trie holds. complete
// visits the nodes of the prefix and those below it.
// * unique_ptr says who owns what: erase on the map frees the child, and with it the whole chain below. With plain
//   pointers you would need a destructor and a loop of delete in remove.
// * walk hands out a plain pointer. It looks at a node and owns nothing, and nullptr means "no such prefix". The two
//   methods that only ask are const, so their helper is const too.
// * children[ch] in count would be a bug: operator [] of a map inserts a missing key. In a const method it does not
//   even compile, which is one more reason to write const.
// * map keeps the letters sorted, so complete needs no sort. The usual alternative is array<unique_ptr<Node>, 26>:
//   faster steps, but 26 pointers in every node. unordered_map has no order.
// <<< HIDE
