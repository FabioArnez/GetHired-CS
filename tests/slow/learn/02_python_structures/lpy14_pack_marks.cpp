// lpy14 · Pack the Marks of a Class
#include "gym.hpp"

vector<long long> pack_marks(const vector<pair<vector<long long>, vector<long long>>>& students) {
    vector<long long> flat;
    for (const auto& [homework, tests] : students) {
        flat.push_back(ssize(homework));
        flat.insert(flat.end(), homework.begin(), homework.end());
        flat.push_back(ssize(tests));
        flat.insert(flat.end(), tests.begin(), tests.end());
    }
    return flat;
}

vector<pair<vector<long long>, vector<long long>>> unpack_marks(const vector<long long>& flat) {
    vector<pair<vector<long long>, vector<long long>>> students;
    vector<long long> rest = flat;
    auto take = [&rest] {
        vector<long long> marks(rest.begin() + 1, rest.begin() + 1 + rest[0]);
        rest.erase(rest.begin(), rest.begin() + 1 + rest[0]);
        return marks;
    };
    while (!rest.empty()) {
        vector<long long> homework = take();
        vector<long long> tests = take();
        students.push_back({homework, tests});
    }
    return students;
}
