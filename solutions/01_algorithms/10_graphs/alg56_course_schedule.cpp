// alg56 · Course Schedule: Cycles and Topological Order
#include "gym.hpp"

bool can_finish(int num_courses, const vector<vector<int>>& prerequisites) {
    // >>> SOLUTION
    // DFS with three colours. (Kahn's algorithm, as in find_order, works just as well.)
    vector<vector<int>> graph(num_courses);
    for (const auto& edge : prerequisites) graph[edge[1]].push_back(edge[0]);  // edge[1] comes before edge[0]

    enum State : char { unseen, on_path, done };
    vector<State> state(num_courses, unseen);
    function<bool(int)> has_cycle = [&](int course) {
        state[course] = on_path;
        for (int next : graph[course]) {
            if (state[next] == on_path) return true;  // an edge back into the current path closes a cycle
            if (state[next] == unseen && has_cycle(next)) return true;
        }
        state[course] = done;  // fully explored: never look at it again
        return false;
    };
    for (int course = 0; course < num_courses; ++course)
        if (state[course] == unseen && has_cycle(course)) return false;
    return true;
    // <<< SOLUTION
}

vector<int> find_order(int num_courses, const vector<vector<int>>& prerequisites) {
    // >>> SOLUTION
    // Kahn's algorithm: repeatedly take a course whose prerequisites are all taken.
    vector<vector<int>> graph(num_courses);
    vector<int> missing(num_courses);  // number of prerequisites not yet taken (the in-degree)
    for (const auto& edge : prerequisites) {
        graph[edge[1]].push_back(edge[0]);
        ++missing[edge[0]];
    }
    queue<int> ready;
    for (int course = 0; course < num_courses; ++course)
        if (missing[course] == 0) ready.push(course);
    vector<int> order;
    while (!ready.empty()) {
        int course = ready.front();
        ready.pop();
        order.push_back(course);
        for (int next : graph[course])
            if (--missing[next] == 0) ready.push(next);  // its last prerequisite was just taken
    }
    if (ssize(order) < num_courses) return {};  // courses on (or behind) a cycle are never ready
    return order;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time and space for both functions.
// * A lambda cannot call itself by name when it is declared with auto. function<bool(int)> allows it, at the price of
//   an indirect call. Alternatives: a helper function, or a lambda that takes itself as a parameter (auto&& self).
// * vector<vector<int>> graph(n) makes n empty lists; vector<int> missing(n) starts with zeros.
// * Recursion is fine for chains of 500 courses. For chains of any length prefer Kahn: a stack overflow is a crash,
//   not an exception.
// * return {} builds an empty vector. return order moves the local vector out (or builds it in place), so do not
//   write std::move there.
// * With a priority_queue and greater<int> in place of the queue you get the smallest order, in O(E + V log V).
// <<< HIDE
