// alg35 · LRU Cache
//
// Build it from an `unordered_map` and a list of your own, or `std::list` (it is a doubly linked list, and moving a
// node with `splice` is allowed).
#include "gym.hpp"

class LRUCache {
public:
    LRUCache(int capacity) : capacity(capacity) {}

    int get(int key) {
        // >>> SOLUTION
        auto it = where.find(key);
        if (it == where.end()) return -1;
        order.splice(order.begin(), order, it->second);  // now the most recently used
        return it->second->second;
        // <<< SOLUTION
    }

    void put(int key, int value) {
        // >>> SOLUTION
        if (auto it = where.find(key); it != where.end()) {  // update: move to the front, never evict
            it->second->second = value;
            order.splice(order.begin(), order, it->second);
            return;
        }
        if (ssize(where) == capacity) {  // full: evict the least recently used first
            where.erase(order.back().first);  // this is why the list stores the keys too
            order.pop_back();
        }
        order.emplace_front(key, value);
        where[key] = order.begin();
        // <<< SOLUTION
    }

private:
    int capacity;
    // >>> SOLUTION
    list<pair<int, int>> order;  // (key, value), the most recently used first
    unordered_map<int, list<pair<int, int>>::iterator> where;
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per operation on average, O(capacity) memory.
// * splice moves a node by changing pointers: nothing is copied, and every iterator stays valid. That is what makes
//   it safe to keep iterators in the map. With a vector or deque they would become invalid.
// * In an interview, ask whether std::list is allowed. If not, write a Node { key, value, prev, next } with two
//   sentinels; who frees the nodes is then a question you should answer before it is asked.
// * Erase from the map before pop_back: afterwards order.back() is another entry.
// * Thread safety: even get changes the order, so a shared (reader) lock is not enough.
// <<< HIDE
