// lcpp03 · Sum of a Linked List
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. The end of the list is `nullptr`.
#include "gym.hpp"

long long sum_list(ListNode* head) {
    long long total = 0;  // the values fit in an int, their sum does not
    // >>> SOLUTION
    while (head) {
        total += head->val;
        head = head->next;
    }
    // <<< SOLUTION
    return total;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * `head` is the function's own copy of a pointer. Moving it along changes nothing for the caller.
// * With `int total` the additions overflow. That is undefined behaviour, and the gym stops the program there.
// * A for loop does the same: for (ListNode* p = head; p; p = p->next) total += p->val;
// <<< HIDE
