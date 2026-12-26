// alg36 · Merge k Sorted Lists
#include "gym.hpp"

ListNode* merge_two(ListNode* a, ListNode* b) {
    ListNode dummy;
    ListNode* tail = &dummy;
    while (a && b) {
        ListNode*& smaller = a->val <= b->val ? a : b;
        tail->next = smaller;
        tail = smaller;
        smaller = smaller->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}

ListNode* merge_k_lists(const vector<ListNode*>& lists) {
    ListNode* merged = nullptr;
    for (ListNode* head : lists) merged = merge_two(merged, head);
    return merged;
}
