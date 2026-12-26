// llink03 · Swap Neighbours in Pairs
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };` with the constructor
// `ListNode(int val, ListNode* next)`. `nullptr` is the empty list. The dummy is a local variable, not a `new` node,
// so `prev` starts as its address.
#include "gym.hpp"

ListNode* swap_pairs(ListNode* head) {
    ListNode dummy(0, head);  // 1. put a dummy in front: the first pair is then a pair like any other
    ListNode* prev = &dummy;  // 2. stand one node early: prev is the node before the pair
    while (prev->next && prev->next->next) {  // is there a whole pair behind prev?
        ListNode* first = prev->next;
        ListNode* second = first->next;
        // 3. rewire: prev -> first -> second -> rest   must become   prev -> second -> first -> rest.
        //    Three links change. Choose an order in which the rest of the list is never cut off.
        // >>> SOLUTION
        first->next = second->next;  // save the rest: it now hangs behind `first`
        second->next = first;
        prev->next = second;
        // <<< SOLUTION
        // ... then step: move prev onto the node that now stands before the next pair.
        // >>> SOLUTION
        prev = first;
        // <<< SOLUTION
    }
    return dummy.next;  // 4. the first real node, whichever it is now
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * dummy.next is read before the function ends, and it points to a node of the list. Returning &dummy would give the
//   caller the address of a variable that no longer exists.
// * Losing a node is not only a wrong answer in C++: nobody can free it any more, which is a memory leak.
// * swap(first->val, second->val) gives the same values, but pointers that other code holds now see another value.
//   For large values it also copies more than three pointers.
// * Without a dummy, a pointer to a link does it: ListNode** link = &head; ... *link = second; link = &first->next;
// <<< HIDE
