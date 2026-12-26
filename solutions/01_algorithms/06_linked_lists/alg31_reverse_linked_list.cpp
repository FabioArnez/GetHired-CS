// alg31 · Reverse a Linked List
//
// Given in gym.hpp: struct ListNode { int val; ListNode* next; };
// Reuse the nodes; do not allocate new ones. nullptr is the empty list.
#include "gym.hpp"

ListNode* reverse_list(ListNode* head) {
    // >>> SOLUTION
    ListNode* prev = nullptr;  // head of the part already reversed
    while (head != nullptr) {
        ListNode* next = head->next;  // save the way forward before overwriting it
        head->next = prev;
        prev = head;
        head = next;
    }
    return prev;  // the old tail
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * The pointers do not own the nodes: nothing is freed here, and nothing leaks because every node stays in the list.
// * The recursive version needs O(n) stack, and a stack overflow in C++ is a crash, not an exception.
// * Shorter with exchange: `prev = exchange(head, exchange(head->next, prev))` does all four steps.
// <<< HIDE
