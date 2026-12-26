// alg32 · Merge Two Sorted Lists
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };` with the constructor `ListNode(int val)`.
// `nullptr` is the empty list.
#include "gym.hpp"

ListNode* merge_two_lists(ListNode* a, ListNode* b) {
    // >>> SOLUTION
    ListNode dummy;           // stands before the real head: no special case for the first node
    ListNode* tail = &dummy;  // last node of the merged list so far
    while (a && b) {
        ListNode*& smaller = a->val <= b->val ? a : b;  // <= takes equal values from a first (stable)
        tail->next = smaller;
        tail = smaller;
        smaller = smaller->next;  // advances a or b
    }
    tail->next = a ? a : b;  // the rest is already sorted: attach it whole
    return dummy.next;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time, O(1) extra space.
// * The dummy node lives on the stack and disappears at the end of the function. `new ListNode()` would leak it.
//   Returning &dummy would be a dangling pointer; dummy.next points to a node of the lists, so it stays valid.
// * ListNode*& is a reference to a pointer: assigning to `smaller` changes a or b itself. Two plain branches of an
//   if do the same with a few more lines.
// * A pointer to a link (ListNode** link = &head; ... *link = node; link = &node->next;) needs no dummy at all.
// * std::list has merge, which also moves nodes without copying them. On vectors, std::merge copies the values.
// * The recursive version needs O(n + m) stack, and a stack overflow in C++ is a crash, not an exception.
// <<< HIDE
