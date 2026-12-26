// llink06 · Split a List Into Two Halves
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. `nullptr` takes the place of `None`. `head` is a
// reference to the caller's pointer. You do not need that: change the links of the nodes, and leave `head` on the
// first node.
// gym: changes its arguments
#include "gym.hpp"

ListNode* split_in_half(ListNode*& head) {
    // >>> SOLUTION
    if (!head) return nullptr;
    ListNode* slow = head;
    ListNode* fast = head;
    // fast jumps only if it lands on a node, so slow ends on the FIRST middle: the last node of the first half
    while (fast->next && fast->next->next) {
        slow = slow->next;
        fast = fast->next->next;
    }
    ListNode* second = slow->next;  // save what the next line cuts off
    slow->next = nullptr;           // cut: the first half ends here
    return second;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, one pass; O(1) extra space.
// * The test reads fast->next at once, so the empty list has to be handled before it. The other usual test,
//   `fast && fast->next`, needs no such line but ends one node later for an even length.
// * A plain `ListNode* head` would do in real code: the function changes nodes, not the caller's pointer. With a
//   reference, `head = head->next` inside the function would move the caller's pointer too, a typical slip.
// * The last two lines are exchange: `return exchange(slow->next, nullptr);` returns the old value and stores the
//   new.
// * std::list keeps its size and gives no access to its nodes. There you split with splice, and need an iterator to
//   the middle first: next(l.begin(), l.size() / 2) walks O(n).
// <<< HIDE
