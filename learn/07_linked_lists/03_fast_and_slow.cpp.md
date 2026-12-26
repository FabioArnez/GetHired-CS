## In C++

Two pointers into the same list are nothing special in C++. The test of the loop is the part that has to be right.

```cpp run like=trace1
int middle_value(ListNode* head) {     // head must be a node
    ListNode* slow = head;             // 1. start both at the head
    ListNode* fast = head;
    while (fast && fast->next) {       // 2. check that fast can jump
        slow = slow->next;             // 3. slow one link ...
        fast = fast->next->next;       //    ... fast two
    }
    return slow->val;                  // 4. fast has run out: slow is in the middle
}

int main() {
    ListNode* head = nullptr;
    for (int x : {4, 9, 1, 5, 8, 3}) head = new ListNode(x, head);  // 3 -> 8 -> 5 -> 1 -> 9 -> 4
    cout << middle_value(head) << "\n";
}
```

Three things to know:

- The order in `fast && fast->next` matters. `&&` stops at the first false part, so `fast->next` is never read through
  a null pointer. `fast->next && fast` crashes at the end of a list with an even number of nodes.
- `ListNode *slow = head, *fast = head;` needs a star for each name. `ListNode* slow = head, fast = head;` declares
  `fast` as a node and not as a pointer, and does not compile. Two lines avoid the question.
- A node that you cut off or skip is still in memory, and other pointers may lead to it. Set `next` to `nullptr` where
  a list must end. A list that never ends is not an error message in C++, but a program that never stops.
