Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern link1
A goods train is a chain of wagons. Each wagon records its own load and which wagon is coupled behind it, and
nothing else. Starting from the engine, find the heaviest load on the train.

- [ ] Binary search for the largest load :: Binary search jumps to the middle of sorted data. A chain has no way to jump, and the loads are in no particular order.
- [x] Walk the chain with one pointer and keep the largest load seen so far :: Every wagon has to be looked at once, and the only way from a wagon to the next is its coupling. One name that moves along and one best-so-far value are enough.
- [ ] Copy the loads into a Python list, sort it and take the last value :: That gives the right answer, at n log n steps and with memory for every load. One look at each wagon is enough to know the largest.
- [ ] A slow and a fast pointer :: Two speeds find a place such as the middle of the chain. The heaviest wagon can be anywhere, so every wagon must be compared.
:::

::: pattern link2
A hospital keeps two waiting lists as linked chains of patient records, each record pointing to the next. The
two must become one chain that takes a record from the first list, then one from the second, and so on in
turns, with the rest of the longer list at the end. The records must be re-linked, not copied.

- [ ] Copy both chains into Python lists, interleave those, and build a new chain :: That copies every record, which the task rules out, and uses memory for all of them. The existing records can be re-linked directly.
- [ ] A slow and a fast pointer on the first chain :: Two speeds find the middle of one chain. Nothing here depends on a middle: the records are taken from the front of each chain in turns.
- [x] A dummy in front of the new chain, and a tail pointer to hang records behind :: The result is put together from existing nodes, taken one at a time. The tail makes every addition O(1), and with the dummy the very first record is no special case.
- [ ] One position at each end, moving towards each other :: A chain in which each record knows only the next can be walked from the front only. And the task takes from the fronts of two chains, not from the two ends of one.
:::

::: pattern link2
A club keeps its membership numbers in a linked chain, sorted from small to large. By mistake some numbers
were entered several times. Every number that occurs more than once must be taken out of the chain
altogether, all its copies, and the first number of the chain may be one of them.

- [x] A dummy in front, then stand one node early and cut out runs of equal numbers :: The chain changes in place, and its first node may be among those that go. With a dummy, every run has a node before it, whose link can be turned past the run.
- [ ] Walk the chain with one pointer and compare each number with the one before it :: Reading finds the repeated numbers but takes nothing out. Removing a run means changing the link of the node before it, so that is the node to stand on.
- [ ] Count the numbers in a dict, then build a new chain from those that occur once :: Correct, but it uses memory for every number and builds new nodes. The chain is sorted, so equal numbers are neighbours and can be cut out during one walk.
- [ ] A slow and a fast pointer :: Two speeds find a fraction of the length, such as the middle. Repeated numbers can sit anywhere in the chain.
:::

::: pattern link3
A necklace maker has a long string of beads, each bead tied to the next. She wants to cut it so that the
first piece holds one third of the beads. She can only move along the string bead by bead, and she does not
want to count the beads first.

- [ ] Two pointers a fixed number of beads apart, moved along together :: A fixed gap finds a place at a known distance from the end. A third of the string is not a known number of beads: it depends on the length.
- [ ] Binary search for the bead at one third :: Binary search has to jump to a position. A string of beads can only be followed bead by bead.
- [x] Two pointers from the first bead, one three times as fast as the other :: A fraction of an unknown length. When the fast pointer reaches the end, the slow one has covered a third of the string.
- [ ] One position at each end of the string, moving towards each other :: Nothing can start at the far end of a string that is only followed forwards. And two positions closing in at the same speed would meet in the middle, not at one third.
:::

::: pattern link3
A train is a chain of wagons, each coupled to the one behind it. The last three wagons must be left at a
siding. Nobody knows how many wagons there are, and the inspector, who starts at the engine, wants to walk
along the train only once. Which coupling must be opened?

- [ ] A slow and a fast pointer :: Different speeds find a fraction of the length, such as the middle. Three wagons from the end is a fixed distance, whatever the length.
- [x] Two pointers three wagons apart, moved together to the end of the train :: A place at a fixed distance from the end. The gap never changes, so when the front pointer is on the last wagon, the back pointer is on the wagon before the last three, and its coupling is the one to open.
- [ ] Walk the train once to count the wagons, then again to the right place :: That works, at the same O(n) cost, but it is two walks, and the inspector wants one.
- [ ] Push every wagon on a stack while walking, then pop four :: It finds the wagon, but the stack holds every wagon of the train: O(n) memory, where two pointers need none.
:::
