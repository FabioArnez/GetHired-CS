// alg33 · Linked List Cycle
//
// Given in gym.hpp: struct ListNode { int val; ListNode* next; };
#include "gym.hpp"

bool has_cycle(ListNode* head) {
    // >>> SOLUTION
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {  // fast checks both steps before it jumps
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;  // the same node, not just the same value
    }
    return false;  // fast fell off the end
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * == on two ListNode* compares addresses: identity, exactly what is needed.
// * `ListNode* slow, fast;` declares one pointer and one node: the star belongs to the name, not to the type.
// * fast->next->next without the check on fast->next follows a null pointer, which is undefined behaviour.
// * An unordered_set<ListNode*> of visited nodes also works, in O(n) memory.
// <<< HIDE
