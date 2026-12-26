// alg34 · Remove the N-th Node From the End
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };` with the constructor
// `ListNode(int val, ListNode* next)`. `nullptr` is the empty list. You do not have to free the removed node.
#include "gym.hpp"

ListNode* remove_nth_from_end(ListNode* head, int n) {
    // >>> SOLUTION
    ListNode dummy(0, head);  // a node before the head: removing the head is no longer special
    ListNode *lead = &dummy, *trail = &dummy;
    for (int i = 0; i <= n; ++i) lead = lead->next;  // n + 1 steps ahead, so trail stops before the target
    while (lead) {
        lead = lead->next;
        trail = trail->next;
    }
    trail->next = trail->next->next;
    return dummy.next;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(L) time in one pass, O(1) space.
// * Who frees the removed node? If the list owns its nodes: ListNode* gone = trail->next; trail->next = gone->next;
//   delete gone. Read gone->next before the delete: afterwards it is undefined behaviour. Ask the interviewer.
// * The dummy is a local variable, so nothing has to be freed. Return dummy.next, not head: head may be the node that
//   was removed.
// * Without a dummy: ListNode** link = &head; move it along with link = &(*link)->next, then *link = (*link)->next.
//   The same line removes the head or any other node.
// * If n could be larger than the length, the first loop would follow a null pointer. State the precondition.
// <<< HIDE
