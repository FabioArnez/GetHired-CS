## In C++

A class looks like this. The fields can have starting values, `throw` refuses a wrong call, and a method that changes
nothing is marked `const`.

```cpp run
class Tally {
public:
    void add(const string& label) {
        ++count;  // inside a method the fields need no `self.`
        last = label;
    }
    void undo() {
        if (count == 0) throw out_of_range("nothing to undo");
        --count;
    }
    int size() const { return count; }  // what len(t) is in Python

    int count = 0;
    string last;
};

int main() {
    Tally t;
    t.add("bus");
    t.add("tram");
    cout << t.size() << " " << t.count << " " << t.last << "\n";
    Tally u;  // a second object, with fields of its own
    cout << u.size() << " " << t.size() << "\n";
    try {
        u.undo();
    } catch (const out_of_range& err) {
        cout << "refused: " << err.what() << "\n";
    }
}
```

In the lab the fields are `private`, as is usual: only the methods can touch them. The class you build is `std::vector`
in small. There `append` is called `push_back`, `delete` is `erase`, and `capacity()` has the same name.

Four things to know for the lab:

- The object owns its block. With a field `unique_ptr<int[]>` the block is freed together with the object, and also
  when you give the field a new block. With a plain `int*` you have to write `delete[]`, a destructor and the copy
  operations.
- An `int[]` does not know its length, and `[]` checks nothing. A read past the block may return any number, and a write
  may damage something else. The gym's build reports such an access of a `vector`, but not of a raw block.
- `delete` is a keyword, so no method can have this name. In your file it is called `remove_at`.
- For any type the class starts with `template <class T>`. How much a full `vector` grows is not fixed by the standard:
  GCC and Clang double the capacity, and Microsoft's library takes one and a half times as much.
