## In C++

The lab has the same five steps. The two lists are fields, and the class is declared like this:

```cpp part
class DisjointSets {
    vector<int> up, size;  // the parents and the sizes: the class owns both lists
    ...
public:
    explicit DisjointSets(int n);
    int find(int x);  // not const: path compression writes into the list
    ...
};
```

Two names differ from the text. `union` is a keyword in C++, so your method is called `unite`. And `parent()` is a
method that returns the list of parents, because the tests look at the trees through it. A field and a method cannot
share a name, so the list needs another one.

The vectors free their memory themselves, so the class needs no destructor. A copy of the structure is independent: it
has its own two lists.

The standard library has no union-find. Boost has one, `boost::disjoint_sets`, but interviews expect you to write it.

Four things to know:

- `explicit` in front of a constructor with one parameter stops C++ from turning a plain number into a structure by
  itself.
- An index of -1 or n does not raise an error. It reads or writes outside the list. Test the item yourself and
  `throw out_of_range("...")`. One test in the right place is enough for all the methods.
- `iota(v.begin(), v.end(), 0)` fills a vector with 0, 1, 2 and so on.
- A `find` that calls itself is common in short solutions. Together with union by size it is safe, because the trees
  stay shallow. Without it, a chain of 100 000 items can use up the stack of the program.
