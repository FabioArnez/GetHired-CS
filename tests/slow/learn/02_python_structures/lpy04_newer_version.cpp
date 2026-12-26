// lpy04 · Which Version Is Newer?
#include "gym.hpp"

int compare_versions(const string& a, const string& b) {
    string x = a, y = b;
    auto take = [](string& version) {
        if (version.empty()) return 0;
        size_t dot = version.find('.');
        int number = stoi(version.substr(0, dot));
        version = dot == string::npos ? "" : version.substr(dot + 1);
        return number;
    };
    while (!x.empty() || !y.empty()) {
        int p = take(x), q = take(y);
        if (p != q) return p < q ? -1 : 1;
    }
    return 0;
}
