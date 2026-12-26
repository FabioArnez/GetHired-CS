// llab01 · Build a Dynamic Array
//
// The array holds values of one type here, `int`. `len(a)` is `size()`. A bad index, and `pop` on an empty array, throw
// `out_of_range("...")`. An index is an `int`, so a negative one can arrive: refuse it too.
// The block is an array with a fixed number of slots. make_unique<int[]>(4) makes one with four zeros, and a field of
// type unique_ptr<int[]> owns it. It cannot tell you its length: keep the capacity in a field of its own.
// `delete` is a keyword in C++, so the last method is called `remove_at`.
// gym: delete is remove_at
#include "gym.hpp"

class DynamicArray {
public:
    // --- step 1
    DynamicArray() {
        // >>> SOLUTION
        slots = make_unique<int[]>(4);
        slot_count = 4;
        // <<< SOLUTION
    }

    int size() const {
        // >>> SOLUTION
        return used;
        // <<< SOLUTION
    }

    int capacity() const {
        // >>> SOLUTION
        return slot_count;
        // <<< SOLUTION
    }

    // --- step 2 (and step 3: growth)
    void append(int x) {
        // >>> SOLUTION
        if (used == slot_count) grow();
        slots[used] = x;  // the first spare slot
        ++used;
        // <<< SOLUTION
    }

    // --- step 2 (and step 4: the index check)
    int get(int i) const {
        // >>> SOLUTION
        check(i);
        return slots[i];
        // <<< SOLUTION
    }

    // --- step 4
    void set(int i, int x) {
        // >>> SOLUTION
        check(i);
        slots[i] = x;
        // <<< SOLUTION
    }

    // --- step 5
    int pop() {
        // >>> SOLUTION
        if (used == 0) throw out_of_range("pop from an empty array");
        --used;
        return slots[used];  // the slot is spare from now on; an int needs no clearing
        // <<< SOLUTION
    }

    // --- step 6
    void insert(int i, int x) {
        // >>> SOLUTION
        if (i < 0 || i > used) throw out_of_range("insert index out of range");  // i == used is an append
        if (used == slot_count) grow();
        for (int j = used; j > i; --j) slots[j] = slots[j - 1];  // from the end, so nothing is overwritten too early
        slots[i] = x;
        ++used;
        // <<< SOLUTION
    }

    int remove_at(int i) {
        // >>> SOLUTION
        check(i);
        int x = slots[i];
        for (int j = i; j < used - 1; ++j) slots[j] = slots[j + 1];  // forwards: slot j takes the value on its right
        --used;
        return x;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    unique_ptr<int[]> slots;  // the block
    int slot_count = 0;       // its number of slots
    int used = 0;             // the slots in use: the values are in slots[0] to slots[used - 1]
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
    // >>> HIDE

    // Move every value to a block with twice as many slots: O(n), but rare.
    void grow() {
        auto bigger = make_unique<int[]>(2 * slot_count);
        for (int i = 0; i < used; ++i) bigger[i] = slots[i];
        slots = move(bigger);  // frees the old block
        slot_count *= 2;
    }

    // Slot `used` may exist (it is spare), so the block cannot do this check.
    void check(int i) const {
        if (i < 0 || i >= used) throw out_of_range("index out of range");
    }
    // <<< HIDE
};

// >>> HIDE
// Notes
// -----
// Complexity: get, set, pop, size and capacity O(1); append O(1) amortised; insert and delete O(n - i). Memory: O(n).
// * slots = move(bigger) hands the new block over and frees the old one. With int* you would write new int[n] and
//   delete[] yourself, and then a destructor, a copy constructor and an assignment operator too (the rule of three).
// * A unique_ptr cannot be copied, so this class cannot be copied either: the compiler says so. With a plain int* it
//   could be, both copies would own the same block, and it would be freed twice.
// * unique_ptr<int[]> checks no index, and neither does [] of vector. at(i) of vector throws out_of_range, as here.
// * As a template: template <class T> class DynamicArray. make_unique<T[]>(n) constructs n objects at once. vector asks
//   for raw memory and constructs an element only when it is added, so its spare slots hold no objects.
// * When vector grows, it moves its elements only if their move constructor is noexcept. Otherwise it copies them.
// <<< HIDE
