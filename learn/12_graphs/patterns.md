Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern graph1
A website has thousands of pages, and each page links to some others. The team wants a list of the pages that
no visitor can get to by starting on the home page and clicking links.

- [ ] Count the links that point to each page, and report the pages with a count of 0 :: A page can have links pointing to it and still be out of reach, when those links sit on pages that are out of reach themselves. The count looks one step back, and the question is about whole chains of clicks.
- [x] Walk the links from the home page with a stack and a set of the pages seen, then report the pages that are not in the set :: "Can get to by clicking" means "can be reached from". One walk marks everything that can be reached, and whatever stays unmarked is the answer.
- [ ] Follow the links from the home page with a recursion that calls itself for every link, as on a tree :: Pages link to each other in circles: the home page to the news, the news back to the home page. A walk without a memory of where it has been goes round for ever.
- [ ] For every page, a search of its own that follows links backwards until the home page turns up :: That answers the question page by page and repeats nearly the same walk thousands of times. One walk forwards from the home page settles every page at once.
:::

::: pattern graph1
In a company a person can have several bosses. A table lists who reports to whom. Count the people who are
below a given manager, directly or through other people, each person once.

- [x] Walk from the manager to the people who report to them, with a stack and a set of the people seen, and count the set :: "Directly or through others" asks for everything that can be reached, and "each person once" is the job of the set: someone with two bosses below this manager is reached twice and counted once.
- [ ] Recursion as on a tree: for every direct report, 1 plus the count of the people below that report :: That is right when everybody has one boss. Here a person with two bosses is reached along two paths and counted twice, together with everyone below them.
- [ ] A dict that counts, for every person, how many bosses they have :: That tells how many links end at each person. It does not tell whether a chain of links leads to them from this manager.
:::

::: pattern graph2
In a puzzle game the board is a grid of squares. Some squares are empty, the others hold a number. When the
player clicks an empty square, the game uncovers it together with every empty square that is connected to it
through empty squares lying side by side. Which squares does one click uncover?

- [ ] Scan the whole board once and uncover every empty square :: Empty squares elsewhere on the board, cut off from the click by numbered squares, have to stay covered. Only the area round the click opens.
- [ ] From the clicked square, go left, right, up and down in straight lines until a numbered square stops each line :: An area of empty squares can bend round corners. Straight lines from the click miss every empty square that is not in its row or its column.
- [x] A flood fill from the clicked square: a stack of cells, the four directions, a mark on every cell that was added :: "Connected through squares lying side by side" describes a region of a grid, and a region is filled by a walk that starts on one of its cells.
:::

::: pattern graph2
A black-and-white scan of a printed page is a grid of pixels. The white paper round the letters must be turned
grey, but the white inside closed letters such as O and B must stay white. The paper reaches the edge of the
scan; the inside of a letter never does.

- [ ] For every white pixel, a flood fill of its own that tells whether this pixel is connected to the edge :: It gives the right picture and repeats the same fill for every pixel of the paper: up to the number of pixels squared, where one fill is enough.
- [x] One flood fill over white pixels that starts from all the white pixels on the edge at once :: The paper is exactly the white that is connected to the edge. Starting from every edge pixel fills all of it in one pass and never gets inside a closed letter.
- [ ] Go along each row from both ends and turn white pixels grey until the first black pixel :: White paper also lies between two letters in the middle of a row, where neither end gets to it without crossing black. The paper hangs together round the letters, not along the rows.
:::

::: pattern graph3
An online encyclopedia has millions of articles that link to one another. In a game, two players are given a
start article and a goal article, and whoever gets from the first to the second with the fewest clicks wins. A
program should find the best possible number of clicks.

- [ ] A depth-first walk from the start article with a set of the articles seen, counting the clicks on the way :: It arrives at the goal if there is a way, but along whatever chain of links it happened to follow, and that chain can be far longer than the best one.
- [x] A breadth-first search from the start article, with a queue and a distance for every article met :: "The fewest clicks", and every click counts the same. The queue hands out the articles in the order of their number of clicks, so the first arrival at the goal cannot be beaten.
- [ ] Recursion that tries every sequence of clicks and keeps the shortest one that arrives :: The number of sequences multiplies with every click, and articles link in circles, so this does not finish. The search needs a memory of the articles it has met.
- [ ] A heap that always hands over the article that is cheapest to get to (Dijkstra's algorithm) :: It would give the right number. But every click costs the same, so the cheapest article is the one that was met first, and a plain queue does the job without the cost of a heap.
:::

::: pattern graph3
A lock has four wheels, each showing a digit from 0 to 9. One move turns one wheel by one digit, up or down,
and 9 stands next to 0. Some combinations are forbidden: the lock jams if it ever shows one of them. Find the
fewest moves from 0000 to the secret combination.

- [ ] Turn each wheel the shorter way round to its digit, one wheel after the other :: That is the fewest moves as long as nothing is forbidden. A forbidden combination on the way forces a detour, and arithmetic on single wheels cannot see it coming.
- [ ] A depth-first walk over the combinations with a set of those seen :: It finds some sequence of moves that avoids the forbidden combinations, usually a very long one. Nothing makes it the shortest.
- [x] A breadth-first search in which a node is a combination and a rule makes its eight neighbours :: "The fewest moves" between situations that a rule connects. No graph is given, but every combination has eight neighbours, and a forbidden one is never entered.
- [ ] Binary search on the answer: can the lock be opened in k moves? :: To decide "in k moves?" you would have to search the combinations anyway, and that search already tells you the fewest moves.
:::

::: pattern graph4
In a spreadsheet many cells hold formulas that use the values of other cells. After a change, every formula has
to be worked out again, each one only after all the cells it uses are up to date. In which order?

- [x] Count for every cell the cells it still waits for; work out a cell with the count 0, lower the counts of the cells that use it, and repeat :: "Each one only after everything it uses" is a set of rules of the form "x before y". The counts produce an order that respects all of them.
- [ ] Sort the cells by the number of cells their formula uses, fewest first :: A count is not an order. A formula that uses a single cell may stand at the end of a long chain of formulas, and has to wait for all of it.
- [ ] A breadth-first search from the changed cell, working out the formulas ring by ring :: A formula can use the changed cell directly and also a cell at the end of a longer chain. Ring by ring it would be worked out too early, with a value from that chain that is not up to date yet.
:::

::: pattern graph4
A chess club has played a season. For some pairs of players the record says "x beat y". The club wants to
print a ranking in which every player stands above everybody they beat, or a note that no such ranking exists.

- [ ] Sort the players by their number of wins :: A player with few wins may have beaten a player with many, and would then stand below them. And sorting always produces a list: it cannot notice that no ranking exists.
- [ ] Union-find: join the two players of every game, and report "impossible" when a game is between two players who are joined already :: That finds a loop when the direction of the results is ignored. If a beat b, a beat c and b beat c, the third game is between two players who are joined already, and yet the ranking a, b, c is fine.
- [x] An arrow from every winner to the loser; take a player whose count of incoming arrows is 0, lower the counts, and repeat :: "x above y" for given pairs is an order that must respect arrows. It fails exactly when the arrows run in a circle, and then some players are never taken.
- [ ] A depth-first walk with a set of the players seen: a circle is found when the walk comes to a player it has seen :: Coming to a player a second time proves no circle. Two different chains of wins can end at the same player without any contradiction.
:::

::: pattern graph5
Ferries run between the islands of an archipelago, and each crossing takes a different number of minutes. Find
the shortest travelling time from one island to another. Changing from one ferry to the next takes no time.

- [ ] A breadth-first search from the first island :: It finds the connection with the fewest crossings. Two short crossings can take less time than one long one, and the queue never looks at the minutes.
- [ ] From each island take the shortest crossing that leaves it, until the goal is reached :: The shortest crossing may lead away from the goal or into a dead end. A choice that looks one step ahead says nothing about the total.
- [ ] Sort all the crossings by their minutes and add them one by one until the two islands are connected :: That collects short crossings from all over the map. The way they happen to form between the two islands need not be the fastest one.
- [x] Dijkstra's algorithm: a heap of (minutes so far, island), always going on from the island that is reached soonest :: Steps with different costs and a question about the smallest total. The search must hand out the islands in the order of their cost, not in the order in which they were met.
:::

::: pattern graph5
Two jugs hold 5 litres and 3 litres, and both are empty. One move fills a jug to the brim from the tap, empties
a jug into the sink, or pours one jug into the other until the first is empty or the second is full. Find a
way to end with exactly 4 litres in the larger jug that takes as little water from the tap as possible.

- [x] Dijkstra's algorithm over the pairs (litres in the first jug, litres in the second): a heap of (litres taken so far, pair), with the moves as the edges :: No graph is given, but a pair of fill levels is a state and a move is an edge with a price: the litres it takes from the tap. Moves with different prices and "as little as possible" call for the search that goes on from the cheapest state.
- [ ] A breadth-first search over the pairs of fill levels, with the moves as the edges :: It finds the way with the fewest moves: six of them, which take 10 litres from the tap. A way of eight moves takes only 9, because it fills the small jug three times and never the large one. Pouring and emptying cost no water, and the queue cannot see that.
- [ ] A depth-first walk over the pairs of fill levels, with a set of the pairs seen :: It finds some way to 4 litres if there is one, with no regard to the number of moves or to the water. Nothing makes that way the cheapest.
:::
