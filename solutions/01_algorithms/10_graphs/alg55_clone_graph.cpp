// alg55 · Clone a Graph
//
// Given in gym.hpp: `struct GraphNode { int val; vector<GraphNode*> neighbors; };` with the constructor
// `GraphNode(int val)`. It plays the part of `Node`. Create the copies with `new`; nobody frees them here.
#include "gym.hpp"

GraphNode* clone_graph(GraphNode* node) {
    // >>> SOLUTION
    if (!node) return nullptr;
    // original -> copy. The copy exists before we explore from it, so a cycle leads back to a known node.
    unordered_map<GraphNode*, GraphNode*> copies{{node, new GraphNode(node->val)}};
    queue<GraphNode*> todo;
    todo.push(node);
    while (!todo.empty()) {
        GraphNode* cur = todo.front();
        todo.pop();
        for (GraphNode* nb : cur->neighbors) {
            auto [it, fresh] = copies.try_emplace(nb);
            if (fresh) {  // the first time we meet nb: copy it and schedule it
                it->second = new GraphNode(nb->val);
                todo.push(nb);
            }
            copies[cur]->neighbors.push_back(it->second);  // the edge between the copies, in the same order
        }
    }
    return copies[node];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time, O(V) extra space.
// * try_emplace does one lookup for "is it there?" and "insert it". `fresh` says whether it was new.
// * Do not write try_emplace(nb, new GraphNode(...)): the node would be created, and leaked, even if nb is known.
// * Pointers can be keys of an unordered_map: they hash by address, that is by identity.
// * Say who owns the new nodes. In production, a Graph object would hold vector<unique_ptr<GraphNode>>, and the
//   neighbours would be plain pointers into it.
// <<< HIDE
