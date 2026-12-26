// alg85 · Reorder a Linked List
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. `nullptr` is the empty list.
// Relink the nodes; nothing is returned.
#include "gym.hpp"

void reorder(ListNode* head) {
    // >>> SOLUTION
    if (!head) return;

    // 1. Middle: slow stops at the end of the first half, which is never shorter than the second.
    ListNode *slow = head, *fast = head;
    while (fast->next && fast->next->next) {
        slow = slow->next;
        fast = fast->next->next;
    }

    // 2. Cut there, and reverse the second half.
    ListNode* rest = slow->next;
    slow->next = nullptr;  // without the cut, the result ends in a cycle
    ListNode* second = nullptr;
    while (rest) {
        ListNode* next = rest->next;
        rest->next = second;
        second = rest;
        rest = next;
    }

    // 3. Put the nodes of the second half between those of the first.
    for (ListNode* first = head; second;) {
        ListNode *first_next = first->next, *second_next = second->next;  // save both ways forward
        first->next = second;
        second->next = first_next;
        first = first_next;
        second = second_next;
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * head is a copy of the caller's pointer: moving it is not visible outside, changing head->next is. Since the first
//   node stays first, ListNode* is enough here. If the head could change: ListNode*& or a returned pointer.
// * The check of fast->next->next is safe only because fast->next is tested before it: && stops at the first false.
// * In an interview, write the steps as small functions (middle, reverse, weave). Each can be tested on its own.
// * A cycle left behind is not just a wrong order: any code that walks the list to free it then frees a node twice.
// * A vector<ListNode*> with two indices is the simple O(n) memory version, and a good first answer.
// <<< HIDE
