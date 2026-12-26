// llink02 · Add Two Lists, Node by Node
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };` with the constructor
// `ListNode(int val, ListNode* next)`, both optional. `nullptr` is the empty list. Make a new node with
// `new ListNode(value)`. You do not have to free any node. All sums fit in an `int`.
#include "gym.hpp"

ListNode* add_lists(ListNode* a, ListNode* b) {
    // >>> SOLUTION
    ListNode* head = nullptr;  // the result list
    ListNode* tail = nullptr;  // its last node, so that adding at the back needs no walk
    while (a || b) {           // go on while either list still has a node
        int value = 0;
        if (a) {  // every arrow needs a node on its left
            value += a->val;
            a = a->next;
        }
        if (b) {
            value += b->val;
            b = b->next;
        }
        auto* node = new ListNode(value);
        if (!head) head = node;  // the first node of the result
        else tail->next = node;  // hang it behind the old tail
        tail = node;
    }
    return head;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time; the result takes O(max(n, m)) nodes, and the walk itself O(1) extra space.
// * a and b are copies of the caller's pointers. Moving them does not change the caller's lists; a->val = 0 would.
// * Every `new` needs an owner. Here the caller gets the whole list and has to delete it node by node. In production
//   code return a vector, a std::list, or nodes held by unique_ptr.
// * A pointer to the link where the next node goes replaces head, tail and the special case for the first node:
//   ListNode** end = &head; ... *end = node; end = &node->next;
// * `ListNode node(value); tail->next = &node;` is a classic mistake: the node dies at the end of the round, and the
//   list keeps a pointer to it.
// <<< HIDE
