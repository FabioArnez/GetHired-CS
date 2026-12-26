Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern back1
A word is to be cut into pieces so that every piece reads the same forwards and backwards, like "a", "bb" or
"aba". Print every way to cut a given word like that.

- [ ] Two pointers closing in from both ends of the word :: That tests whether one piece reads the same both ways. It is useful inside the solution, but it does not go through the places where the word can be cut.
- [x] Backtracking: choose where the next piece ends, explore the rest of the word, undo :: Every way is wanted, and a way is a series of choices: the end of the first piece, then of the second, and so on. One path of pieces grows and shrinks, and it is recorded when the word is used up.
- [ ] A table with one cell for each position, holding the number of ways to cut the word up to there :: That counts the ways, each cell from earlier cells. The task is to print the cuts themselves, and a count has forgotten them.
- [ ] One greedy pass that always cuts off the longest piece that reads the same both ways :: That produces one way of cutting the word. Every other way is never looked at.
:::

::: pattern back1
Six guests sit in a row along one side of a table. A list names the pairs of guests who must not sit next to
each other. Print every seating order that respects the list.

- [ ] A topological order from in-degrees :: That handles rules of the form "X must come before Y" and delivers one order. "Not next to each other" is not such a rule, and every seating is wanted.
- [ ] Sort the guests by name, then one pass that swaps neighbours who must not sit together :: A swap can put another forbidden pair side by side, and at best the pass ends with one seating.
- [x] Backtracking that fills the seats one by one: choose a guest, explore, undo :: Every seating is wanted, and each is a series of choices with a rule between neighbours. The search fills one seat per level, leaves out guests who are seated or forbidden next to the last one, and takes each choice back to try the next.
- [ ] A breadth-first search for the fewest steps :: Nothing is to be made as short as possible: every seating has six seats. A search for the fewest steps finds one nearest goal, not every arrangement.
:::

::: pattern back2
A Sudoku has nine rows and nine columns, and some of its cells hold a digit. Fill every empty cell so that no
digit appears twice in a row, in a column or in one of the nine boxes of three by three cells.

- [x] Backtracking with a check: try a digit, test its row, column and box, undo if stuck :: The choices depend on each other, and a digit that looks fine now may turn out wrong many cells later, so the search must be able to undo it. The check refuses most digits at once, which keeps the tree small.
- [ ] One greedy pass: put the smallest digit that fits into each empty cell and move on :: The smallest digit that fits now can leave a later cell without any digit at all, and a single pass has no way to take it back.
- [ ] A flood fill from the cells that hold a digit :: A flood fill spreads from cell to neighbouring cell to find what is connected. The rules here tie together cells that share a row, a column or a box, and no cell has to be "reached".
- [ ] A breadth-first search for the fewest steps :: Every solution takes the same number of steps, one for each empty cell. The queue would have to hold a huge number of half-filled boards.
:::

::: pattern back2
A robot lawnmower starts in one corner of a garden that is drawn as a grid. Some cells are flower beds, which
it cannot enter. It moves one cell up, down, left or right at a time. Decide whether it can mow every cell of
lawn in one go without entering any cell twice.

- [ ] A flood fill from the corner :: That tells whether every cell of lawn can be reached, which is needed but not enough. A lawn in the shape of a T can be reached everywhere and still cannot be mown in one go without entering a cell twice.
- [ ] A breadth-first search with a queue :: That finds the fewest steps to every cell, and each cell joins the queue once. It keeps no record of which cells one particular route has used.
- [ ] A table with rows and columns in which each cell is filled from the cells above it and to its left :: That works when a route only moves right and down. This route may turn back up and to the left, so what is possible from a cell depends on the whole route so far.
- [x] Backtracking on the grid: mark a cell, try its four neighbours, unmark it :: The question is about one route and the cells it has used so far. A cell that one attempt gives up is needed again by the next, so the marks must grow and shrink with the route.
:::
