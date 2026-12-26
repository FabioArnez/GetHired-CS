// llink04 · Insert Into a Sorted List
//
// Given in gym.hpp: `struct ListNode { int val; ListNode* next; };` with the constructor
// `ListNode(int val, ListNode* next)`. `nullptr` is the empty list. Make the new node with `new ListNode(x)`. You do
// not have to free any node.
#include "gym.hpp"

ListNode* insert_sorted(ListNode* head, int x) {
    // >>> SOLUTION
    ListNode dummy(0, head);  // a node in front: "before the first node" is then an ordinary place
    ListNode* prev = &dummy;  // stand one node early
    while (prev->next && prev->next->val < x) prev = prev->next;  // step past every node that must stay in front of x
    auto* node = new ListNode(x);
    node->next = prev->next;  // point the new node first ...
    prev->next = node;        // ... then turn the old link
    return dummy.next;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for the walk, O(1) for the insertion itself, O(1) extra space.
// * `prev->next = new ListNode(x, prev->next)` does both links in one line: the new node is complete before the
//   assignment changes prev->next.
// * The same walk with a pointer to a link needs no dummy, a favourite of C++ interviewers: ListNode** link = &head;
//   while (*link && (*link)->val < x) link = &(*link)->next; *link = new ListNode(x, *link);
// * std::list::insert(it, x) is O(1) once you have the iterator. Finding the place still walks: lower_bound on list
//   iterators makes O(log n) comparisons and O(n) steps.
// * For many insertions into sorted data, multiset does each one in O(log n).
// <<< HIDE
