```cpp part
struct ListNode {                 // given; == on two ListNode* asks whether they are the same node
    int val;
    ListNode* next;
    ListNode(int val = 0, ListNode* next = nullptr) : val(val), next(next) {}
};
```

```cpp
ListNode* from_values(const vector<int>& values) {
    ListNode dummy;               // on the stack: nothing to free, but return dummy.next, never &dummy
    ListNode* tail = &dummy;
    for (int x : values) {
        tail->next = new ListNode(x);  // append
        tail = tail->next;
    }
    return dummy.next;            // also works when the result is empty
}
```

```cpp
ListNode* reverse_list(ListNode* head) {
    ListNode *prev = nullptr, *cur = head;
    while (cur) {
        ListNode* nxt = cur->next;  // save the way forward
        cur->next = prev;           // flip one link
        prev = cur;                 // advance
        cur = nxt;
    }
    return prev;                    // new head
}
```

```cpp
ListNode* middle(ListNode* head) {
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {    // check BOTH before jumping two steps
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return nullptr;  // compares pointers: the list has a cycle
    }
    return slow;                    // the loop ended normally: slow is at the middle
}
```
