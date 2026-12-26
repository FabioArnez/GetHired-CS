// alg36 · Merge k Sorted Lists
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };`. `nullptr` is the empty list.
// `<` on two `ListNode*` compiles, but it compares addresses, not values.
#include "gym.hpp"

ListNode* merge_k_lists(const vector<ListNode*>& lists) {
    // >>> SOLUTION
    // priority_queue keeps the "largest" element on top, so the order is reversed to get the smallest value.
    auto later = [](const ListNode* a, const ListNode* b) { return a->val > b->val; };
    priority_queue<ListNode*, vector<ListNode*>, decltype(later)> heads;
    for (ListNode* head : lists)
        if (head) heads.push(head);

    ListNode dummy;
    ListNode* tail = &dummy;
    while (!heads.empty()) {
        tail->next = heads.top();  // the smallest of the current heads
        heads.pop();
        tail = tail->next;
        if (tail->next) heads.push(tail->next);  // its successor takes its place
    }
    return dummy.next;  // the last node was the end of its list, so its next is already nullptr
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(N log k) time, O(k) extra space.
// * A comparator says whether a comes before b, and priority_queue shows the element that comes last. For a min-heap
//   the comparator is therefore "greater".
// * It must be a strict weak ordering: with >= instead of >, two equal values would each come before the other, which
//   is undefined behaviour.
// * Equal values need no tie-breaker here, because the comparator never looks at anything but the value. The merge is
//   then not stable; add the index of the list to the comparison if that matters.
// * pop returns nothing: read top first. Since C++20, a lambda without captures needs no argument in the constructor.
// * Without a heap: merge the lists in pairs (alg32), log k rounds of O(N), O(1) extra space if done in place.
// <<< HIDE
