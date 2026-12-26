Questions for the placement check: can the learner already run a recursion over a tree in their head, tell the
walks apart, and use the rule of a binary search tree?

::: predict
Every `TreeNode` holds a value and two links, `left` and `right`, each to another node or to `None`. What does
this program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def f(node):
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return node.val
    return f(node.left) + f(node.right)

root = TreeNode(2, TreeNode(7, TreeNode(1)), TreeNode(4, TreeNode(3), TreeNode(6)))
print(f(root))
```

`f` adds up the values of the leaves: a node without children returns its own value, and every other node
returns what its two subtrees return, without adding its own. The leaves are 1, 3 and 6. The node 7 has one
child: its missing right subtree answers 0.
:::

::: quiz
A binary tree has the root 5. The children of 5 are 3 (left) and 8 (right), and the children of 3 are 1 (left)
and 4 (right). Which walk lists the values in the order 1, 4, 3, 8, 5?

- [ ] Pre-order (node, left subtree, right subtree) :: Pre-order handles a node before everything below it, so it would start with the root: 5, 3, 1, 4, 8.
- [ ] In-order (left subtree, node, right subtree) :: In-order puts a node between its two subtrees, so 3 would stand between 1 and 4: 1, 3, 4, 5, 8.
- [x] Post-order (left subtree, right subtree, node) :: Right. Every node comes after everything below it: 1 and 4 before 3, and the root last.
- [ ] Breadth first (level by level) :: Level by level starts at the top: 5, then 3 and 8, then 1 and 4.
:::

::: quiz
In a binary search tree, every value in the left subtree of a node is smaller than the node's value, and every
value in its right subtree is larger. The value 17 is inserted into this one, without moving any other node.
Where does it go?

```text
        20
       /  \
     10    30
       \
        15
```

- [ ] It becomes the left child of 30 :: 17 is smaller than 30, but it is also smaller than the root, 20. Everything smaller than 20 has to be in the left subtree of 20.
- [x] It becomes the right child of 15 :: Right. 17 is smaller than 20 (go left), larger than 10 (go right) and larger than 15 (go right), and that link is empty.
- [ ] It becomes the left child of 10 :: The left link of 10 is empty, but the left subtree of 10 is for values smaller than 10.
- [ ] It becomes the new root, with 20 below it :: A plain insert never moves a node. It walks down from the root by comparing and attaches the new value at the first empty link it reaches.
:::
