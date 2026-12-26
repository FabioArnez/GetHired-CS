// llink02 · Add Two Lists, Node by Node
#include "gym.hpp"

ListNode* add_lists(ListNode* a, ListNode* b) {
    ListNode* head = nullptr;
    while (a || b) {
        int value = 0;
        if (a) {
            value += a->val;
            a = a->next;
        }
        if (b) {
            value += b->val;
            b = b->next;
        }
        auto* node = new ListNode(value);
        if (!head) {
            head = node;
            continue;
        }
        ListNode* last = head;  // walks to the end for every new node
        while (last->next) last = last->next;
        last->next = node;
    }
    return head;
}
