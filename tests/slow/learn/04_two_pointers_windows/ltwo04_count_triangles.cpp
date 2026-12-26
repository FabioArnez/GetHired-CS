// ltwo04 · Count the Triangles
#include "gym.hpp"

int count_triangles(const vector<int>& lengths) {
    vector<int> a = lengths;
    sort(a.begin(), a.end());
    int count = 0;
    for (int i = 0; i < ssize(a); ++i)
        for (int j = i + 1; j < ssize(a); ++j)
            for (int k = j + 1; k < ssize(a); ++k)
                if (a[i] + a[j] > a[k]) ++count;
    return count;
}
