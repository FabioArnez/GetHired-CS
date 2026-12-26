// alg85 · Reorder a Linked List
#include "gym.hpp"

void reorder(ListNode* head) {
    while (head && head->next && head->next->next) {
        ListNode* before_last = head;
        while (before_last->next->next) before_last = before_last->next;
        ListNode* last = before_last->next;
        before_last->next = nullptr;
        last->next = head->next;
        head->next = last;
        head = last->next;
    }
}
