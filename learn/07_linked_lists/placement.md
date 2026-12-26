Questions for the placement check: can the learner already walk a linked list, compare its costs with a Python
list, and change links in a safe order?

::: predict
A node holds a value in `val` and the node after it in `next`. What does this program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(2, ListNode(7, ListNode(4, ListNode(9, ListNode(5)))))
total = 0
cur = head
while cur and cur.next:
    total += cur.val
    cur = cur.next.next
print(total, cur.val)
```

Each round adds the value of `cur` and then moves `cur` two links on: from 2 to 4, and from 4 to 5. On the node
5 the test fails, because 5 has no node after it, so its value is not added: the total is 2 + 4. `cur` is still
on the node 5, the last one.
:::

::: quiz
Which of these is O(1) on a Python list of n values, but O(n) on a singly linked list of n nodes that a program
holds only by its first node?

- [ ] Putting a new value in front of all the others :: It is the other way round. The linked list ties one new node to the old first node. The Python list has to move every value one slot to the right.
- [x] Reading the value at position n // 2 :: Right. The Python list computes where that slot is. The linked list has no index arithmetic: the only way to that node is to follow n // 2 links from the first node.
- [ ] Finding out whether a given value occurs :: Both have to look at the values one after the other, so both are O(n).
- [ ] Removing the first value :: The linked list moves its `head` name to the second node, in one step. The Python list closes the gap by moving every other value one slot to the left.
:::

::: quiz
In a singly linked list every node keeps the node after it in its field `next`. The node `a` is followed by
other nodes. The program has names for `a` and for a new node `x`, and for nothing else. Which lines put `x`
directly behind `a` and keep the rest of the list?

- [ ] `a.next = x` and then `x.next = a.next` :: After the first line, `a.next` is already `x`. The second line then ties `x` to itself, and the nodes that followed `a` cannot be reached any more.
- [x] `x.next = a.next` and then `a.next = x` :: Yes. The old link of `a` is read while it still leads to the rest of the list, and only then is it turned to `x`.
- [ ] `a.next = x` alone: Python keeps the old link for the rest of the list :: A node has one `next`. Overwriting it does not keep the old value anywhere, and the new node's own `next` is still `None`.
- [ ] `x.next = a` and then `a.next = x` :: That makes `x` lead back to `a` and `a` lead to `x`: a loop of two nodes, with the rest of the list cut off.
:::
