## In C++

The lab has the same four steps, and the items are `int`. The class owns one `vector`, and that is all its memory. So
the compiler writes a correct copy, move and destructor, and you write none of them:

```cpp part
class MinHeap {
public:
    MinHeap(const vector<int>& values = {});
    int size() const;    // const: this method does not change the heap
    int peek() const;
    void push(int x);
    int pop();
    ...
private:
    vector<int> items;   // the tree, level by level
    void sift_up(int i);
    void sift_down(int i);
};
```

The two helpers are private, so the tests cannot call them. They read `items` through a small method that is given,
`contents()`: in C++ a method cannot have the name of a field.

`peek`, `pop` and `replace` on an empty heap throw `out_of_range`. The library does less: there it is undefined
behaviour.

**In the standard library** the container is `priority_queue`, and `make_heap`, `push_heap` and `pop_heap` do the same
work on a vector of your own. None of them has a `replace`.

Four things to know:

- `size()` of a vector is unsigned. A loop that counts down to index 0 needs a signed `int i`, because `i >= 0` is
  always true for a `size_t`.
- `items[i]` with an index past the end is undefined behaviour. In `sift_down`, test that a child exists before you
  read it, on the left of the `&&`.
- `swap(items[i], items[j])` exchanges two items. For large items it moves them and does not copy.
- The generic version is `template <class T, class Compare = less<T>>`. Use only `compare(a, b)` on the items, as the
  library does, and a type needs no other operator.
