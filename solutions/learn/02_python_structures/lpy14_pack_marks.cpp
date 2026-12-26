// lpy14 · Pack the Marks of a Class
//
// A mark may need more than 32 bits, so all the numbers are `long long`. A student is a pair (homework, tests).
#include "gym.hpp"

vector<long long> pack_marks(const vector<pair<vector<long long>, vector<long long>>>& students) {
    // >>> SOLUTION
    vector<long long> flat;
    for (const auto& [homework, tests] : students) {
        for (const auto* marks : {&homework, &tests}) {  // two lists per student, so two counts
            flat.push_back(ssize(*marks));
            flat.insert(flat.end(), marks->begin(), marks->end());  // copied as they are: nobody inspects them
        }
    }
    return flat;
    // <<< SOLUTION
}

vector<pair<vector<long long>, vector<long long>>> unpack_marks(const vector<long long>& flat) {
    // >>> SOLUTION
    vector<pair<vector<long long>, vector<long long>>> students;
    auto it = flat.begin();  // at the start of every round: the count of a homework list
    auto take = [&it] {      // read a count and as many marks, and move `it` behind them
        long long count = *it++;
        vector<long long> marks(it, it + count);
        it += count;
        return marks;
    };
    while (it != flat.end()) {
        vector<long long> homework = take();
        vector<long long> tests = take();
        students.push_back({homework, tests});
    }
    return students;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and space in both directions. `it` only moves forwards.
// * insert(end, first, last) appends a whole range. It is the `extend` of Python.
// * The two calls of take stand in two statements on purpose. In a function call such as make_pair(take(), take()) the
//   order of the arguments is not fixed, and the two lists could be swapped. Braces do go from left to right.
// * push_back({move(homework), move(tests)}) hands over the memory of the two vectors and copies no marks.
// * flat.erase(flat.begin(), it) after every student moves the rest to the front: O(n^2).
// * it + count behind flat.end() is undefined behaviour. When the numbers come from outside, compare count with
//   flat.end() - it first.
// <<< HIDE
