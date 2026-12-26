## In C++

The lab has the same five steps, and the values are `int`. In an interview you would declare the class like this:

```cpp part
template <class T>
class LinkedDeque {
    struct Node {
        T val;
        Node* prev = nullptr;
        Node* next = nullptr;
    };
    ...
};
```

**Who owns the nodes?** `prev` and `next` are plain pointers: they lead to a node, but they do not own it. Something
else must free the nodes. In a textbook class that is you: each push calls `new`, each removal calls `delete`, and a
destructor walks along the chain. In this lab a `vector<unique_ptr<Node>>` owns all nodes and frees them at the end,
so you can think about the links only. It also gives each node a number, and the tests use the numbers, because they
cannot hold a pointer.

`unique_ptr` for `next` and a plain pointer for `prev` is another common design. `shared_ptr` in both directions is a
mistake: two neighbours keep each other alive, and nothing is ever freed.

**In the standard library** this class is `std::list`. `l.erase(it)` removes in O(1), and `l.splice(l.begin(), l, it)`
moves a node to the front in O(1) without copying the value. An iterator plays the part of the node that you hold, and
it stays valid until its own element is erased. `std::deque` is not a linked list: it stores blocks, and erasing in
its middle is O(n).

Four things to know:

- If a class frees memory in its destructor, it also needs a copy constructor and an assignment, or you delete them:
  `LinkedDeque(const LinkedDeque&) = delete;`. The copy that the compiler writes copies the pointers, and both objects
  then free the same nodes. This is the "rule of three", a favourite question about this class.
- If the sentinels are members of the class (`Node head, tail;`), the links hold addresses inside the object. Such an
  object must not be moved either.
- Reach both neighbours before you change a link. After `before->next = node`, the old neighbour is no longer behind
  `before`.
- An empty deque does not raise anything by itself. `pop_front` on it would unlink a sentinel, so test the count first
  and throw. The standard containers do not test: `pop_front` on an empty `std::list` is undefined behaviour.
