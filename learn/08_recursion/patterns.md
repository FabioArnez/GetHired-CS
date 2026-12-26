Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern rec1
A folder holds files and other folders, those folders hold files and folders again, and nobody knows how deep
that goes. Report the total size of everything inside one folder.

- [ ] Two nested loops: the outer one over the folders, the inner one over their files :: That reaches the files one level down and stops there. Every further level would need another loop, and the number of levels is not known.
- [x] A function that adds up the files of a folder and calls itself for every folder inside it :: A folder inside a folder is a smaller input of the same shape, and "nobody knows how deep" is the signal. The size of a folder is the size of its files plus the size of each inner folder, asked in the same way.
- [ ] Running totals (prefix sums) over the list of all files :: Running totals answer questions about consecutive stretches of one flat list. Here there is no flat list yet: finding all the files is the problem.
- [ ] Sort the files by size, then one pass :: Sorting helps when the order of the sizes matters. A total does not depend on any order, and the files in the inner folders still have to be found first.
:::

::: pattern rec1
The menu of a website has entries, an entry may open a sub-menu with entries of its own, and so on. Print every
entry on a line of its own, moved two spaces to the right for every menu it sits inside.

- [ ] One loop over the entries of the main menu :: That prints the top level only. The entries of the sub-menus are inside the entries, not after them.
- [ ] A queue: take an entry from the front and add the entries of its sub-menu at the back :: First come, first served prints the whole top level before any sub-menu, so an entry would no longer stand directly above the entries of its own sub-menu.
- [x] A function that prints the entries of one menu and calls itself, with a level one larger, for each sub-menu :: A sub-menu is a menu: the same shape, smaller. Each call passes the level down as an argument, and the sub-menu is printed completely before the next entry of the menu above it.
- [ ] Count the entries in a dict :: A count says how many entries there are. The task is to print each one, in its place and with its level.
:::

::: pattern rec2
A team has 14 tasks, each with a number of hours. Every task is done either on Monday or on Tuesday, and no day
may get more than 8 hours. In how many ways can the tasks be shared out between the two days?

- [x] A function that decides one task, Monday or Tuesday, then calls itself for the next task :: One decision with two choices for each task, and every complete series of decisions has to be counted: a tree with one level for each task. Each call passes down the hours that are left on the two days. With 14 tasks that is at most 2¹⁴ leaves, about 16,000.
- [ ] Sort the tasks by hours, then give each one to the day that has fewer hours so far :: That builds one way of sharing them out, and not even always a valid one. The question is how many ways there are.
- [ ] Two pointers that close in from both ends of the sorted tasks :: Two pointers find pairs in sorted data. A way of sharing out 14 tasks is not a pair of tasks.
- [ ] A window that grows on the right and shrinks on the left :: A window covers tasks that stand next to each other in the list. The tasks of one day can be any of the 14, in no particular stretch.
:::

::: pattern rec2
A ruler of 64 units needs a mark at every unit. The mark in the middle is the longest. The middle of each half
gets a mark one size shorter, the middle of each quarter a mark shorter again, and so on down to the single
units. Draw all the marks.

- [ ] Binary search for the position of each mark :: Binary search keeps one half and throws the other away. Here both halves need their marks.
- [ ] One pass from left to right that remembers the size of the last mark :: The size of a mark does not follow from the mark before it: the sizes run 1, 2, 1, 3, 1, 2, 1, 4. It follows from how the ruler was cut around it.
- [ ] A stack of the marks that are still open :: A stack suits things that open and close, where the most recent one must be finished first. Nothing opens or closes here: every mark is drawn once.
- [x] A function that marks the middle of a range, then calls itself for each half :: Each half of a ruler is a ruler again, with the same rule and a middle mark one size shorter. Two calls on halves: one call for each mark, and a stack no deeper than the number of mark sizes.
:::
