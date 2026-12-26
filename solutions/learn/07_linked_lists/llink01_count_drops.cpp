// llink01 · Count the Drops
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. `nullptr` takes the place of `None`: it is the
// empty list, and the `next` of the last node.
#include "gym.hpp"

int count_drops(ListNode* head) {
    int drops = 0;
    ListNode* cur = head;            // 1. start at the head
    while (cur && cur->next) {       // 2. stop when cur has no node after it to compare with
        // 3. use the node: if the node after cur holds a smaller value than cur, count one drop.
        // >>> SOLUTION
        if (cur->next->val < cur->val) ++drops;
        // <<< SOLUTION
        // 4. step along the link.
        // >>> SOLUTION
        cur = cur->next;
        // <<< SOLUTION
    }
    return drops;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * A pointer is true when it is not nullptr, so `cur && cur->next` is the short form. && stops at the first false
//   part, so cur->next is never read through a null pointer. Reading it would be undefined behaviour, usually a
//   crash.
// * The function only reads. `const ListNode* head` would say so, and the compiler would refuse cur->val = 0.
// * On a vector the same loop is `for (int i = 1; i < ssize(v); ++i) drops += v[i] < v[i - 1];`. It is also faster in
//   practice: the values stand next to each other in memory, and nodes can be anywhere.
// <<< HIDE
