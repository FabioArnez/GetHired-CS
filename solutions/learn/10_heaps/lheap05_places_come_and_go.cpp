// lheap05 · The Cut-off When Places Come and Go
//
// A vector has one type of element, so every event is a string here: "+", "-", or a score such as "50". A
// `priority_queue<int>` has its largest number on top, and with `greater<>` its smallest. So nothing has to be
// negated.
#include "gym.hpp"

vector<optional<int>> cutoffs(const vector<string>& events) {
    priority_queue<int> outside;  // the lower group, without a place: outside.top() is the highest of them
    priority_queue<int, vector<int>, greater<>> inside;  // the upper group, with a place: inside.top() is the lowest
    int places = 0;
    vector<optional<int>> notes;
    for (const string& event : events) {
        if (event == "+") {
            ++places;
        } else if (event == "-") {
            --places;
        } else {
            int score = stoi(event);
            // 1. Enter on the right side: compare the score with the border and push it into its group.
            // >>> SOLUTION
            if (!inside.empty() && score > inside.top()) inside.push(score);
            else outside.push(score);
            // <<< SOLUTION
        }
        int want = min<int>(places, outside.size() + inside.size());  // how many scores belong inside now
        if (ssize(inside) < want) {
            // 2a. One too few inside: move the item at the border in.
            // >>> SOLUTION
            inside.push(outside.top());
            outside.pop();
            // <<< SOLUTION
        } else if (ssize(inside) > want) {
            // 2b. One too many inside: move the item at the border out.
            // >>> SOLUTION
            outside.push(inside.top());
            inside.pop();
            // <<< SOLUTION
        }
        // 3. read the border
        if (inside.empty()) notes.push_back(nullopt);
        else notes.push_back(inside.top());
    }
    return notes;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time per event, O(1) to read the cut-off, O(n) memory.
// * top() on an empty priority_queue is undefined behaviour, not an exception. Test empty() first, on the left of the
//   &&.
// * pop() returns nothing. A crossing is always two steps: push the top into the other group, then pop it here. In
//   the opposite order the value is gone.
// * min needs two arguments of one type. min<int> chooses it, because places is an int and size() is unsigned.
// * A type for the events is cleaner than strings: variant<int, char>, or a struct with an enum for the kind.
// * One multiset with an iterator at the border solves the same problem. Two heaps are faster, because a vector lies
//   in one piece of memory and every node of a multiset is allocated on its own.
// <<< HIDE
