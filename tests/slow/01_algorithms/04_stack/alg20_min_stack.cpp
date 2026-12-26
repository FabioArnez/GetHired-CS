// alg20 · Min Stack
#include "gym.hpp"

class MinStack {
public:
    void push(int x) { items.push_back(x); }
    int pop() {
        int x = items.back();
        items.pop_back();
        return x;
    }
    int top() const { return items.back(); }
    int get_min() const { return *min_element(items.begin(), items.end()); }

private:
    vector<int> items;
};
