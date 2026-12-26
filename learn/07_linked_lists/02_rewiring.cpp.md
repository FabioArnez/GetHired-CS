## In C++

The four steps stay the same. The dummy is an ordinary local variable, and `prev` starts as its address.

```cpp run like=trace2
ListNode* remove_above(ListNode* head, int limit) {
    ListNode dummy(0, head);           // 1. put a dummy in front
    ListNode* prev = &dummy;           // 2. stand one node early
    while (prev->next) {
        if (prev->next->val > limit) {
            ListNode* gone = prev->next;
            prev->next = gone->next;   // 3. rewire: skip the node behind prev ...
            delete gone;               //    (nothing leads to it any more, so free it)
        } else {
            prev = prev->next;         // 3. ... or step. Never both.
        }
    }
    return dummy.next;                 // 4. the first real node, whichever it is now
}

int main() {
    ListNode* head = nullptr;
    for (int x : {4, 8, 2, 9, 7}) head = new ListNode(x, head);  // 7 -> 9 -> 2 -> 8 -> 4
    head = remove_above(head, 5);
    cout << head->val << " " << head->next->val << "\n";
}
```

To put a node behind `prev`, both links fit in one line. The new node gets its `next` before `prev->next` changes:

```cpp
void insert_after(ListNode* prev, int val) {
    prev->next = new ListNode(val, prev->next);
}
```

Four things to know:

- Python frees a node when nothing leads to it. C++ does not: a node that you skip stays in memory for ever (a leak),
  unless you `delete` it. Read `gone->next` **before** the `delete`. Afterwards it is undefined behaviour.
- `delete` only what was made with `new`, and only if the function owns the nodes. If the caller may still hold a
  pointer to the node, do not free it. Ask in the interview.
- Return `dummy.next`, never `&dummy`: the dummy no longer exists after the `return`.
- Many C++ programmers use a pointer to a link instead of a dummy: `ListNode** link = &head;`. Then `*link` is `head`
  or the `next` of some node, and `link = &(*link)->next` is the step.
