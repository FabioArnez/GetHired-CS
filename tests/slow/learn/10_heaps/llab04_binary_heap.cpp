// llab04 · Build a Binary Heap
// gym: items is contents
#include "gym.hpp"

class MinHeap {  // a right heap, but peek and pop search the whole vector for what is always at index 0
public:
    MinHeap(const vector<int>& values = {}) : items(values) { heapify(); }

    const vector<int>& contents() const { return items; }

    int size() const { return items.size(); }

    int peek() const {
        if (items.empty()) throw out_of_range("the heap is empty");
        return *min_element(items.begin(), items.end());
    }

    void push(int x) {
        items.push_back(x);
        for (int i = size() - 1; i > 0 && items[i] < items[(i - 1) / 2]; i = (i - 1) / 2) swap(items[i], items[(i - 1) / 2]);
    }

    int pop() {
        int top = peek();
        items[0] = items.back();
        items.pop_back();
        sift_down(0);
        return top;
    }

    void heapify() {
        for (int i = size() / 2 - 1; i >= 0; --i) sift_down(i);
    }

    int replace(int x) {
        int top = peek();
        items[0] = x;
        sift_down(0);
        return top;
    }

private:
    vector<int> items;

    void sift_down(int i) {
        while (2 * i + 1 < size()) {
            int child = 2 * i + 1;
            if (child + 1 < size() && items[child + 1] < items[child]) ++child;
            if (items[child] >= items[i]) break;
            swap(items[i], items[child]);
            i = child;
        }
    }
};
