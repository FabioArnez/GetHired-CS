// llab03 · Build a Linked Deque
//
// All values are `int`. The links are pointers, but the tests cannot hold a pointer. So every node also has a number:
// a push returns the number of its new node, and `remove` and `move_to_front` receive one. Two helpers are given at
// the end of the class: `make_node(x)` makes a node and returns its number, `node(id)` gives you the pointer to it.
// `nodes` owns the nodes, so you never write `new` or `delete`. In the tests, a text such as "a" stands for a number.
// `len(d)` is `size()`. A pop from an empty deque throws `out_of_range("pop from an empty deque")`.
#include "gym.hpp"

struct Node {
    int val = 0;
    Node* prev = nullptr;
    Node* next = nullptr;
};

class LinkedDeque {
public:
    // --- step 1
    LinkedDeque() {
        // >>> SOLUTION
        head.next = &tail;
        tail.prev = &head;
        // <<< SOLUTION
    }

    int size() const {
        // >>> SOLUTION
        return count;
        // <<< SOLUTION
    }

    int push_back(int x) {
        // >>> SOLUTION
        int id = make_node(x);
        link_between(node(id), tail.prev, &tail);
        ++count;
        return id;
        // <<< SOLUTION
    }

    vector<int> to_list() const {
        // >>> SOLUTION
        vector<int> values;
        for (const Node* cur = head.next; cur != &tail; cur = cur->next) values.push_back(cur->val);
        return values;
        // <<< SOLUTION
    }

    // --- step 2
    int push_front(int x) {
        // >>> SOLUTION
        int id = make_node(x);
        link_between(node(id), &head, head.next);
        ++count;
        return id;
        // <<< SOLUTION
    }

    // --- step 3
    int pop_front() {
        // >>> SOLUTION
        if (count == 0) throw out_of_range("pop from an empty deque");  // head.next would be the tail sentinel
        return take_out(head.next);
        // <<< SOLUTION
    }

    int pop_back() {
        // >>> SOLUTION
        if (count == 0) throw out_of_range("pop from an empty deque");
        return take_out(tail.prev);
        // <<< SOLUTION
    }

    // --- step 4
    int remove(int id) {
        // >>> SOLUTION
        return take_out(node(id));
        // <<< SOLUTION
    }

    // --- step 5
    void move_to_front(int id) {
        // >>> SOLUTION
        unlink(node(id));
        link_between(node(id), &head, head.next);  // the same node again: the count is unchanged
        // <<< SOLUTION
    }

    LinkedDeque(const LinkedDeque&) = delete;  // no copies: the links of a copy would lead into this deque
    LinkedDeque& operator=(const LinkedDeque&) = delete;

private:
    vector<unique_ptr<Node>> nodes;  // the owner of every node that was ever made; a number is a position in it

    int make_node(int x) {
        nodes.push_back(make_unique<Node>(x));
        return ssize(nodes) - 1;
    }

    Node* node(int id) { return nodes[id].get(); }

    // >>> SOLUTION
    Node head;  // sentinel: stands before the first value
    Node tail;  // sentinel: stands after the last value
    int count = 0;
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
    // >>> HIDE

    // Put a node between two neighbours: four links. The neighbours arrive as arguments, so they were read before any
    // link changed.
    static void link_between(Node* node, Node* before, Node* after) {
        node->prev = before;
        node->next = after;
        before->next = node;
        after->prev = node;
    }

    // Take a node out: its two neighbours point at each other. The sentinels guarantee that both exist.
    static void unlink(Node* node) {
        node->prev->next = node->next;
        node->next->prev = node->prev;
        node->prev = node->next = nullptr;  // a removed node no longer leads into the chain
    }

    int take_out(Node* node) {
        unlink(node);
        --count;
        return node->val;
    }
    // <<< HIDE
};

// >>> HIDE
// Notes
// -----
// Costs: every method O(1) except to_list, O(n). Memory: one node per value, plus the two sentinels.
// * The sentinels are members of the class, not nodes on the heap. The links then contain addresses inside the
//   object, so a copied or moved deque would point into the old one. Deleting the copy operations also stops the
//   moves.
// * A Node* does not own its node. Here the vector of unique_ptr owns them all, and frees them when the deque dies.
//   The usual version calls `new` in each push and `delete` in each removal, and needs a destructor that walks the
//   chain.
// * In this version a removed node stays in memory until the end. A list of free numbers would let the next push use
//   it again, but then an old number may suddenly mean another node.
// * std::list is this class: doubly linked, with O(1) erase(it) and splice(begin(), *this, it), which is
//   move_to_front. Its iterators play the part of the numbers, and they stay valid until their own element is erased.
// * std::deque is something else: blocks of memory with fast access by index, and O(n) erase in the middle.
// <<< HIDE
