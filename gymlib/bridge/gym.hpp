// What every C++ exercise can use: the common headers, the node types and NotImplemented.
#pragma once

#include <algorithm>
#include <array>
#include <bit>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <deque>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <queue>
#include <random>
#include <set>
#include <sstream>
#include <stack>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

using namespace std;

struct ListNode {
    int val;
    ListNode* next;
    ListNode(int val = 0, ListNode* next = nullptr) : val(val), next(next) {}
};

struct TreeNode {
    int val;
    TreeNode* left;
    TreeNode* right;
    TreeNode(int val = 0, TreeNode* left = nullptr, TreeNode* right = nullptr) : val(val), left(left), right(right) {}
};

// A graph node (alg55). Named GraphNode so that `Node` stays free for your own classes.
struct GraphNode {
    int val;
    vector<GraphNode*> neighbors;
    GraphNode(int val = 0) : val(val) {}
};

// Any value as text, for looking at it while you work: cout << show(nums) << "\n"; prints [1, 2, 3].
template <class T>
string show(const T& x) {
    auto join = [](const auto& items, const char* open, const char* close, auto text) {
        string out = open;
        for (const auto& item : items) out += (out.size() > 1 ? ", " : "") + text(item);
        return out + close;
    };
    if constexpr (is_same_v<T, bool>) return x ? "true" : "false";
    else if constexpr (is_same_v<T, char>) return string("'") + x + "'";
    else if constexpr (is_integral_v<T>) return to_string(x);
    else if constexpr (is_floating_point_v<T>) {
        ostringstream out;
        out << setprecision(15) << x;
        return out.str().find_first_not_of("-0123456789") == string::npos ? out.str() + ".0" : out.str();
    } else if constexpr (is_null_pointer_v<T>) return "nullptr";
    else if constexpr (is_convertible_v<const T&, string_view>) return "\"" + string(string_view(x)) + "\"";
    else if constexpr (is_same_v<remove_cv_t<remove_pointer_t<T>>, ListNode>) {
        if constexpr (is_pointer_v<T>) {
            string out;
            int left = 100;  // a list with a cycle has no end
            for (const ListNode* node = x; node && left-- > 0; node = node->next) out += to_string(node->val) + " -> ";
            return left < 0 ? out + "..." : out + "nullptr";
        } else return show(&x);
    } else if constexpr (is_pointer_v<T>) return x ? "a pointer" : "nullptr";
    else if constexpr (requires { x.has_value(); *x; }) return x.has_value() ? show(*x) : "nullopt";
    else if constexpr (requires { typename T::mapped_type; })
        return join(x, "{", "}", [](const auto& item) { return show(item.first) + ": " + show(item.second); });
    else if constexpr (requires { typename T::key_type; }) return join(x, "{", "}", [](const auto& item) { return show(item); });
    else if constexpr (requires { x.begin(); typename T::value_type; })
        return join(x, "[", "]", [](const auto& item) { return show(static_cast<typename T::value_type>(item)); });
    else if constexpr (requires { tuple_size<T>::value; })
        return apply([](const auto&... part) {
            string out;
            ((out += (out.empty() ? "" : ", ") + show(part)), ...);
            return "(" + out + ")";
        }, x);
    else {
        ostringstream out;
        out << x;
        return out.str();
    }
}

// Thrown by the parts of a stub you have not written yet.
struct NotImplemented : logic_error {
    NotImplemented() : logic_error("not written yet") {}
};
