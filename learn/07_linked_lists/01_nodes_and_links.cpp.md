## In C++

A link is a pointer, and `nullptr` takes the place of `None`. The arrow reads a field through a pointer: `cur->val`.

```cpp part
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int val = 0, ListNode* next = nullptr) : val(val), next(next) {}
};
```

This struct is given in the exercises and in the programs of this page.

```cpp run like=trace1
int largest(ListNode* head) {            // head must be a node, not nullptr
    int result = head->val;
    ListNode* cur = head;                // 1. start at the head
    while (cur) {                        // 2. stop at nullptr
        result = max(result, cur->val);  // 3. use the node
        cur = cur->next;                 // 4. step along the link
    }
    return result;
}

int main() {
    ListNode* head = nullptr;                                 // an empty list
    for (int x : {6, 2, 8, 5}) head = new ListNode(x, head);  // built at the front: 5, 8, 2, 6
    cout << largest(head) << "\n";
}
```

While you work, `cout << show(head)` prints a whole list: `5 -> 8 -> 2 -> 6 -> nullptr`.

Four things to know:

- `cur->next` with `cur == nullptr` is not an exception that you can catch. It is undefined behaviour, and usually the
  program crashes. Every arrow needs a reason why the pointer on its left is a node.
- `ListNode node(4);` lives until the end of its block. A node that must stay in a list after the function has
  returned is made with `new ListNode(4)`.
- What `new` makes, somebody must `delete`. The interview sites ignore this, and so may you in the exercises. Say one
  sentence about it: who owns the nodes, and who frees them.
- `==` on two pointers asks "is this the same node?", like `is` in Python. It does not compare the values.
