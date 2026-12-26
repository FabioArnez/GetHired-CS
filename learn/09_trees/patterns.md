Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern tree1
A hanging mobile is a binary tree: every rod has a left part and a right part hanging from it, and at the ends
hang weights. Decide whether the mobile is in balance everywhere: at every rod, the total weight hanging on the
left equals the total weight hanging on the right.

- [x] Recursion over the tree: each call returns the total weight below it :: A rod can only be judged once the totals of both of its parts are known. "Ask both subtrees, then combine" delivers them, and the rod compares the two answers.
- [ ] A breadth-first walk with a queue, from the top rod down :: Level by level reaches a rod before anything is known about the weights that hang below it.
- [ ] Count the weights in a dict, then compare the counts of the two sides :: Counts forget where a weight hangs, and the question is all about which side of which rod it is on.
- [ ] Sort the weights, then one pass with a pointer at each end :: Sorting orders the weights by size. Their place in the mobile, which is what matters, is lost.
:::

::: pattern tree1
A knock-out tournament is a binary tree: every leaf is a player with a rating, and every other node is a match
between the winners of the two matches (or players) below it. The player with the higher rating always wins.
Report the rating of the winner of every match.

- [ ] A heap of all the ratings, popped from the best downwards :: A heap hands you the best rating overall, which is the winner of the final. The winners of the other matches depend on who meets whom.
- [x] Recursion over the tree: each call returns the best rating in its subtree :: The winner of a match is the better of the winners of the two matches below it: two answers from the subtrees, combined with `max`.
- [ ] Sort the ratings, then binary search for each match's winner :: Sorting the ratings forgets the draw: which players are in which half of the tree.
- [ ] A breadth-first walk with a queue, starting with the final :: The final is the last match to be decided. A walk from the top reaches every match before the matches that feed it.
:::

::: pattern tree2
A file manager shows a folder tree as an indented list: each folder on a line of its own, followed straight away
by everything inside it, indented one step further.

- [x] A depth-first walk in pre-order that passes the depth down :: A folder's line must come before its contents, and all of its contents before the next folder on the same level: node first, then each subtree in full.
- [ ] A depth-first walk in post-order that passes the depth down :: Post-order would print a folder's line after everything inside it, so the list would read from the bottom up.
- [ ] A breadth-first walk with a queue of (folder, depth) pairs :: Level by level prints all the top folders first and their contents much later, so nothing stands under the folder it belongs to.
- [ ] Sort the folder names, then one pass over the sorted list :: An alphabetical list has lost which folder is inside which.
:::

::: pattern tree2
A company's organisation chart is a tree with the director at the top. Find a person with a first-aid
certificate who is as few levels below the director as possible.

- [ ] Recursion over the tree: ask both subtrees and combine :: It works, but it has to visit the whole company and compare depths, even when a certified person sits two levels from the top.
- [ ] A depth-first walk in pre-order that stops at the first certified person :: Depth first goes all the way down one department first. The first match it meets may be at the very bottom while a better one waits in the next department.
- [x] A breadth-first walk with a queue that stops at the first certified person :: Breadth first hands over the people in order of depth, so the first match is a nearest one and the walk can stop there.
- [ ] A dict from each person to their manager, built in one pass :: A lookup of managers does not say who is certified or how deep anybody is. The levels still have to be walked.
:::

::: pattern tree3
A binary search tree holds the scores of all the players of a game, all different. Print the scores from the
lowest to the highest.

- [ ] Copy the scores into a list and sort it :: It gives the right output in O(n log n), but it throws away the order that the tree already holds.
- [ ] A breadth-first walk with a queue :: That lists the scores by their depth in the tree, which has nothing to do with their size.
- [x] An in-order walk of the tree :: In a search tree everything smaller is on the left and everything larger on the right, so left subtree, node, right subtree is the sorted order, in O(n).
- [ ] Push all the scores on a heap and pop them one by one :: A heap sorts in O(n log n) too. The tree already is sorted, if it is read in the right order.
:::

::: pattern tree3
The appointments of one day are kept in a balanced binary search tree, each as its starting minute. For a
requested minute, decide whether an existing appointment starts within 15 minutes of it, before or after.

- [ ] Recursion over the tree: ask both subtrees whether they hold such an appointment :: That visits every appointment. The order of the tree lets one comparison at a node rule out one of its subtrees.
- [x] Walk down one path from the root and keep the closest minute passed on each side :: The nearest appointments below and above the requested minute both lie on the search path for it, so about log n comparisons are enough.
- [ ] A breadth-first walk that stops at the first appointment within 15 minutes :: Breadth first orders the appointments by depth in the tree, not by time, so it may look at nearly all of them.
- [ ] A fixed-size window that slides over the appointments :: A window slides over a row of items in order. The data here is in a tree, and one path of comparisons already finds the neighbours.
:::

::: pattern tree4
An archive is a tree of folders. Every folder holds some files of its own and at most two folders below it. The archive
is to be copied to a disc of 700 MB, but only one folder, with everything inside it, can be taken. Report the folder
whose total size comes closest to 700 MB.

- [ ] Recursion over the tree: each call returns the best folder in its part of the archive :: The parent has to work out its own total next, and the name of the best folder further down does not tell it how large its two parts are.
- [ ] For every folder, walk through everything inside it and add up the sizes :: Correct, and it adds up the same files again for every folder that lies above them. In an archive that is nested deeply that is n² steps.
- [x] Recursion over the tree: each call returns the total size of its folder, and a variable outside keeps the closest folder so far :: What a parent needs (a total) is not what is asked for (a folder somewhere in the tree). One walk delivers both, if each has its own place.
- [ ] A breadth-first walk with a queue that stops at the first folder close to 700 MB :: Level by level reaches a folder before anything inside it has been added up. And "close" is only known when all the folders have been compared.
:::

::: pattern tree4
The villages of a valley are joined by roads in the shape of a binary tree, with the market town at the top. The number
of people in each village is known, and so is their total. Closing one road cuts the valley in two parts. Report the
road whose closing leaves the two parts as equal in people as possible.

- [ ] Sort the villages by the number of people, then add them up from the largest until half of the total is reached :: That finds a set of villages with half of the people. Cutting one road cannot separate any set you like: the part cut off is a village with everything below it.
- [x] Recursion over the tree: each call returns the number of people in its subtree, and a variable outside keeps the best road so far :: Closing the road above a village cuts off exactly its subtree. The parent needs the count of people, and the comparison with half of the total is recorded on the side, at every village.
- [ ] Close each road in turn and count the people in the two parts :: Correct and slow: one count of the whole valley for each road, n² steps, although the counts of a small part are contained in the count of every larger one.
- [ ] Recursion over the tree: each call returns the best road in its subtree :: To judge the road above it, the parent has to know how many people live below. A road that was good further down does not say that.
:::
