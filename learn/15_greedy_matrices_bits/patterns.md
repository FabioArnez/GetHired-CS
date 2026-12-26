Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern greedy1
A kiosk sells one kind of ticket, for 5 crowns. The customers stand in a queue and each pays with a 5, a 10
or a 20 crown note. The register is empty when the kiosk opens. Decide whether every customer in the queue can be
given the exact change.

- [x] One pass that carries how many 5s and 10s the register holds, and gives a 10 when it can :: The queue fixes the order, and the register is all that the past leaves behind: two small counts. Giving the 10 first is safe: a 10 is only ever of use in the change for a 20, while a 5 is of use everywhere, so holding on to the 5s never hurts.
- [ ] A table over amounts, as for paying a sum with the fewest coins :: A table is for problems where the best-looking choice can be wrong and the choices must be compared. Here one way of giving change is never worse than the other, so there is nothing to compare.
- [ ] Backtracking: for every customer who pays with a 20, try both ways of giving change, and undo :: It finds the answer, and the number of paths doubles with every 20 in the queue. Nothing has to be tried when one of the two ways is never worse.
- [ ] Sort the notes by size, then one pass :: The customers are served in the order in which they stand. Sorted, all the 5s would come first, and a queue that fails in its real order would seem to work.
:::

::: pattern greedy1
A weather station measures the temperature at noon on every day of the year. At the end of each day its
website shows how many days ago the hottest noon of the year so far was.

- [ ] A stack kept in decreasing order, as for "the nearest earlier day that was hotter" :: That stack answers a harder question: the nearest hotter day, which may be yesterday. The website wants the hottest of all the days so far, and that needs no stack.
- [ ] A heap of all the temperatures so far, with the hottest on top :: It would work, and it stores the whole year for a question that one number answers. Nothing ever leaves this heap, so its top changes only when a hotter day arrives.
- [x] One pass that carries the highest temperature so far, and its day :: Everything before today matters only through one fact, the best so far, and one comparison a day keeps it up to date.
- [ ] Sort the days by temperature :: The answer is wanted at the end of every day, for the days up to then. Sorting needs the whole year, and it loses which day came when.
:::

::: pattern mat1
A game is played on a board of n by n squares. After every move the program must decide whether the player
who moved now owns a whole row, a whole column or one of the two long diagonals.

- [ ] Flood fill from the square that was played, over neighboring squares of the same player :: A flood fill finds squares that touch, in any shape. Squares in the shape of an L touch as well, and they are not a line.
- [x] Walk row `r`, column `c` and the two diagonals, `r == c` and `r + c == n - 1` :: A line on a board is a family of cells that share a number: the row, the column, `r - c` or `r + c`. At most four short loops over such cells decide it: the row and the column of the square, and a diagonal if the square lies on one.
- [ ] A dict of counts: how many squares each player owns :: A count says how many, not where. n squares in one row and n squares scattered over the board give the same count.
- [ ] A table (dynamic programming) filled row by row :: A table pays when the answer for a cell is built from the answers for earlier cells. A whole line can be checked directly, and only the lines through the last move can have changed.
:::

::: pattern mat1
A photo is stored as a grid of brightness values. To soften it, every value has to be replaced by the average
of the values that its four neighbors had in the original photo.

- [ ] One pass that overwrites each cell as soon as its average is known :: The cell to its right and the cell below it will then read a value that has been softened already, and their results are no longer averages of the original photo.
- [ ] Breadth-first search from every cell :: A search answers "what can be reached, and in how many steps?". Here every cell looks at its four direct neighbors and no further.
- [ ] A table (dynamic programming): each cell from the cell above it and the cell to its left :: That is the opposite case. In such a table a cell is meant to use the new values of earlier cells. Here it must not see them.
- [x] Work out every new value from the old grid into a second grid, then use the second grid :: Every new value depends on the old values of other cells, so reading and writing must be kept apart: a second grid, or two passes.
:::

::: pattern bits1
A word game has a dictionary of 200,000 words. Millions of times in one game it must decide whether two given
words have at least one letter in common.

- [ ] Compare every letter of one word with every letter of the other :: Correct, and for two words of ten letters that is a hundred comparisons, millions of times over.
- [x] A number per word with one bit per letter; test whether `&` of two numbers is 0 :: Which of the 26 letters occur in a word is 26 yes-or-no facts, and they fit into one number. A mask switches on the bit of each letter once, in advance. After that a single `&` compares all 26 pairs of switches.
- [ ] A trie of the dictionary :: A trie shares the beginnings of words and answers questions about prefixes. Two words can have a letter in common anywhere, whatever they begin with.
- [ ] Sort the letters of each word, then walk the two sorted words with two pointers :: Better than comparing all pairs, and still a walk over both words for every question. Only the fact "this letter occurs" matters, and 26 such facts need no walk.
:::

::: pattern bits1
A storage box keeps its data on four disks of equal size and has a fifth disk of the same size for safety.
When any one of the five disks breaks, its contents must be rebuilt from the other four.

- [ ] Keep a copy of one data disk on the fifth disk :: That protects the disk that was copied. When one of the other three breaks, the copy is of no help.
- [x] Keep the XOR of the four data disks on the fifth; XOR the four disks that are left :: In an XOR of many values, everything that occurs twice cancels. The disks that are still there cancel against their share of the fifth disk, and what is left over is the disk that is missing.
- [ ] Keep a dict of counts on the fifth disk: how often each byte value occurs on the four disks :: Counts say how often a value occurs, not where. A disk cannot be put back in order from them.
- [ ] Put the contents of the four disks into a trie :: A trie stores strings so that common beginnings are shared. It is a way to look words up, and it would need room for the data of all four disks, not for one.
:::
