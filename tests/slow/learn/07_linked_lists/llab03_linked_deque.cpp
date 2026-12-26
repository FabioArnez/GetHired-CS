// llab03 · Build a Linked Deque
#include "gym.hpp"

struct Node {
    int val = 0;
    Node* prev = nullptr;
    Node* next = nullptr;
};

// Right answers, but every method walks along the chain from the head.
class LinkedDeque {
public:
    LinkedDeque() {
        head.next = &tail;
        tail.prev = &head;
    }

    int size() const {
        int n = 0;
        for (const Node* cur = head.next; cur != &tail; cur = cur->next) ++n;
        return n;
    }

    int push_back(int x) {
        int id = make_node(x);
        link_between(node(id), before(&tail), &tail);
        return id;
    }

    vector<int> to_list() const {
        vector<int> values;
        for (const Node* cur = head.next; cur != &tail; cur = cur->next) values.push_back(cur->val);
        return values;
    }

    int push_front(int x) {
        int id = make_node(x);
        link_between(node(id), &head, head.next);
        return id;
    }

    int pop_front() {
        if (head.next == &tail) throw out_of_range("pop from an empty deque");
        return take_out(head.next);
    }

    int pop_back() {
        if (head.next == &tail) throw out_of_range("pop from an empty deque");
        return take_out(before(&tail));
    }

    int remove(int id) { return take_out(node(id)); }

    void move_to_front(int id) {
        take_out(node(id));
        link_between(node(id), &head, head.next);
    }

private:
    vector<unique_ptr<Node>> nodes;
    Node head, tail;

    int make_node(int x) {
        nodes.push_back(make_unique<Node>(x));
        return ssize(nodes) - 1;
    }

    Node* node(int id) { return nodes[id].get(); }

    Node* before(Node* node) {
        Node* cur = &head;
        while (cur->next != node) cur = cur->next;
        return cur;
    }

    static void link_between(Node* node, Node* before, Node* after) {
        node->prev = before;
        node->next = after;
        before->next = node;
        after->prev = node;
    }

    int take_out(Node* node) {
        Node* neighbour = before(node);
        neighbour->next = node->next;
        node->next->prev = neighbour;
        return node->val;
    }
};
