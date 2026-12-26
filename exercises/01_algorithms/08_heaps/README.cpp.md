```cpp
void heap_operations(vector<int> items, int k) {
    priority_queue<int> biggest;                           // a MAX-heap: top() is the largest
    priority_queue<int, vector<int>, greater<>> smallest;  // a min-heap
    smallest.push(5);                                      // O(log n)
    int x = smallest.top();                                // O(1) peek
    smallest.pop();                                        // O(log n), returns nothing
    priority_queue<int> all(items.begin(), items.end());   // O(n): build from a list
    // there is no replace: pop, then push
    nth_element(items.begin(), items.begin() + k, items.end(), greater<>());   // O(n): the k largest come first
    partial_sort(items.begin(), items.begin() + k, items.end());               // O(n log k): the k smallest, sorted
    auto by_size = [](const string& a, const string& b) { return a.size() > b.size(); };
    priority_queue<string, vector<string>, decltype(by_size)> shortest(by_size);  // `>` puts the smallest on top
}
```

```cpp
vector<int> k_largest(const vector<int>& nums, int k) {
    priority_queue<int, vector<int>, greater<>> heap;  // min-heap with the k largest so far
    for (int x : nums) {
        if (ssize(heap) < k) {
            heap.push(x);
        } else if (x > heap.top()) {            // beats the weakest of the top k
            heap.pop();
            heap.push(x);
        }
    }
    vector<int> out;                            // heap.top() is the k-th largest
    for (; !heap.empty(); heap.pop()) out.push_back(heap.top());
    return out;
}
```

```cpp
struct RunningMedian {
    priority_queue<int> low;                            // max-heap with the smaller half
    priority_queue<int, vector<int>, greater<>> high;   // min-heap with the larger half

    void add(int x) {
        low.push(x);                                    // route through low: keeps low <= high
        high.push(low.top());
        low.pop();
        if (high.size() > low.size()) {                 // keep size(low) == size(high) (+1)
            low.push(high.top());
            high.pop();
        }
    }
    double median() {
        if (low.size() > high.size()) return low.top();
        return (low.top() + high.top()) / 2.0;          // 2.0: with 2 the half would be lost
    }
};
```
