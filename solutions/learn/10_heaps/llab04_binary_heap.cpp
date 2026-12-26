// llab04 · Build a Binary Heap
//
// All items are `int`. `len(h)` is `size()`. On an empty heap `peek`, `pop` and `replace` throw
// `out_of_range("the heap is empty")`. The helpers `sift_up` and `sift_down` are at the end of the class. Do not use
// `priority_queue`, `push_heap`, `pop_heap`, `make_heap` or `sort`. The tests read `items` through the given method
// `contents`, because in C++ a method cannot have the name of a field.
// gym: items is contents
#include "gym.hpp"

class MinHeap {
public:
    MinHeap(const vector<int>& values = {}) : items(values) {  // a copy: the caller's vector is left alone
        if (!items.empty()) heapify();                         // step 3
    }

    const vector<int>& contents() const { return items; }  // for the tests

    // --- step 1
    int size() const {
        // >>> SOLUTION
        return items.size();
        // <<< SOLUTION
    }

    int peek() const {
        // >>> SOLUTION
        if (items.empty()) throw out_of_range("the heap is empty");
        return items[0];
        // <<< SOLUTION
    }

    void push(int x) {
        // >>> SOLUTION
        items.push_back(x);  // the only place that keeps the shape rule: the next free position
        sift_up(size() - 1);
        // <<< SOLUTION
    }

    // --- step 2
    int pop() {
        // >>> SOLUTION
        if (items.empty()) throw out_of_range("the heap is empty");
        int top = items[0];
        items[0] = items.back();  // the last position is the only one that can go without leaving a gap
        items.pop_back();
        sift_down(0);  // does nothing if the heap is empty now
        return top;
        // <<< SOLUTION
    }

    // --- step 3
    void heapify() {
        // >>> SOLUTION
        for (int i = size() / 2 - 1; i >= 0; --i) sift_down(i);  // from the last item that has a child to the root
        // <<< SOLUTION
    }

    // --- step 4
    int replace(int x) {
        // >>> SOLUTION
        if (items.empty()) throw out_of_range("the heap is empty");
        int top = items[0];
        items[0] = x;  // the shape does not change, so only the order needs repair: one sift down
        sift_down(0);
        return top;
        // <<< SOLUTION
    }

private:
    vector<int> items;  // the tree, level by level: the children of items[i] are items[2i+1], items[2i+2]

    // --- step 1: the item at index i may be smaller than its parent, so move it up until it is not
    void sift_up(int i) {
        // >>> SOLUTION
        while (i > 0) {
            int parent = (i - 1) / 2;
            if (items[i] >= items[parent]) break;
            swap(items[i], items[parent]);
            i = parent;
        }
        // <<< SOLUTION
    }

    // --- step 2: the item at index i may be larger than a child, so move it down until it is not
    void sift_down(int i) {
        // >>> SOLUTION
        int n = size();
        while (2 * i + 1 < n) {  // a leaf has no children
            int child = 2 * i + 1;
            if (child + 1 < n && items[child + 1] < items[child]) ++child;  // the smaller of the two moves up
            if (items[child] >= items[i]) break;
            swap(items[i], items[child]);
            i = child;
        }
        // <<< SOLUTION
    }
};

// >>> HIDE
// Notes
// -----
// Costs: peek and size O(1); push, pop and replace O(log n); heapify O(n). Memory: the vector and nothing else.
// * In heapify the loop index must be signed. With size_t, `i >= 0` is always true, and --i jumps from 0 to a huge
//   index.
// * In pop, items.back() is read before pop_back(). For a heap of one item both lines touch the same element, which
//   is fine, and sift_down(0) then finds no child.
// * A template version is template <class T, class Compare = less<T>>. Compare items only with `cmp(a, b)`, never
//   with >=, so that a type needs one operator. Move the items (std::move) instead of copying them.
// * The library version is priority_queue<int, vector<int>, greater<>>. Built from a range, it uses make_heap, which
//   is the O(n) heapify. It has no replace.
// * Faster in practice: keep the sinking item in a variable and move the children up into the hole, instead of a full
//   swap on every level.
// <<< HIDE
