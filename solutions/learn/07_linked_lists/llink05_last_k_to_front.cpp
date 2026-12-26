// llink05 · Move the Last k Nodes to the Front
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. `nullptr` takes the place of `None`: it is the
// `next` of the last node.
#include "gym.hpp"

ListNode* last_k_to_front(ListNode* head, int k) {
    ListNode* front = head;
    for (int i = 0; i < k; ++i) front = front->next;  // 1. open the gap: front is k nodes ahead of the head
    ListNode* back = head;
    while (front->next) {  // 2. move both together until front is ON the last node
        // >>> SOLUTION
        front = front->next;
        back = back->next;
        // <<< SOLUTION
    }
    // 3. back is now the node before the last k nodes, and front is the last node.
    //    Remember the first of the last k nodes, cut the list behind back, and tie the last node to the old head.
    // >>> SOLUTION
    ListNode* new_head = back->next;  // save what the next line cuts off
    back->next = nullptr;             // back becomes the last node
    front->next = head;               // the old last node now leads to the old first node
    // === STUB
    // ListNode* new_head = nullptr;
    // // TODO: your code here
    // throw NotImplemented();
    // <<< SOLUTION
    return new_head;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, one walk; O(1) extra space.
// * k < n is a precondition. With k >= n the first loop follows a null pointer, which is undefined behaviour. Say so,
//   or reduce k first: k %= n, which needs the length.
// * Without the line back->next = nullptr the list becomes a ring. A walk over it never ends, and code that frees the
//   nodes one by one frees the first one twice.
// * On a vector this is std::rotate(v.begin(), v.end() - k, v.end()): O(n) moves of values, no links.
// * std::list does it in O(k) steps without touching the values: l.splice(l.begin(), l, prev(l.end(), k), l.end()).
// <<< HIDE
