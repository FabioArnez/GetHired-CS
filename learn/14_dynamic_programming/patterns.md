Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern dp1
A corridor has 300 lamps in a row, and switching on lamp number i costs `cost[i]` a night. Among any three lamps
that stand next to each other, at least one must be on. What does the cheapest lighting cost?

- [ ] Cut the row into groups of three lamps and switch on the cheapest lamp of each group :: The rule holds for every three neighbours, also for three that lie across two groups. If one group lights its first lamp and the next group its last, four dark lamps stand in between.
- [x] A list with one cell for each lamp: the cheapest lighting up to there with that lamp on, from the three cells before it :: The rule reaches only three lamps back: the lamp that was on before lamp i is one of the three before it. So a cell needs a fixed few earlier cells, and one pass fills the list.
- [ ] Backtracking that tries "on" and "off" for every lamp and keeps the cheapest setting that obeys the rule :: That walks through up to 2³⁰⁰ settings to find one number. Settings that agree on the last lamp that is on go on in the same way, so their beginnings need not be told apart.
- [ ] A window of three lamps that slides along the row and switches on the cheapest lamp it covers :: Every stretch of three then has a lamp, but too many are on. With the costs 1, 9, 2, 2, 9, 1 the windows switch on three lamps for 4, and the third and the last lamp alone would do for 3.
:::

::: pattern dp1
A border of 50 tiles in a row is laid from blue tiles and white tiles. Three blue tiles next to each other are
not allowed. In how many different ways can the border be laid?

- [ ] Backtracking that lays every allowed border tile by tile and counts the finished ones :: There are more than a million million allowed borders, and each would have to be built. Only their number is asked.
- [ ] A function that calls itself for the three shorter lengths and adds the results, with no memory :: The rule is right, but the three calls ask for the same lengths again and again, and the tree of calls grows as fast as the number of borders.
- [x] A list filled from short borders to long ones, in which each cell is the sum of the three cells before it :: A border ends with a white tile that is followed by no, one or two blue tiles, and in front of that white tile lies a complete shorter border. The three cases do not overlap, so a cell adds a fixed few earlier cells.
- [ ] A breadth-first search that grows all the borders level by level, one tile at a time :: A breadth-first search finds the fewest steps to a goal. Here every border has the same 50 tiles, nothing is searched for, and the queue would have to hold every border.
:::

::: pattern dp2
An exam lasts 90 minutes and has 30 questions. For each question you know how many whole minutes it would take
you and how many marks it brings, and a question brings its marks only if you finish it. What is the largest
number of marks you can reach?

- [ ] Sort the questions by marks per minute and answer them in that order while the time lasts :: Take one question of 50 minutes for 60 marks and two of 45 minutes for 50 marks each. The rule starts with the first, and then nothing fits into the 40 minutes that are left: 60 marks. The other two fill the 90 minutes and bring 100.
- [ ] Backtracking over every selection of questions, keeping the best one that fits :: Thirty questions have 2³⁰ selections, about a thousand million. Most of that work is repeated: all that matters about the questions decided so far is how many minutes they use.
- [x] A table over the minutes 0 to 90: question by question, the most marks for each number of minutes, with the question or without it :: Time is used up, and every question is answered or left. The only thing to remember about the questions before it is how many minutes are left, a small whole number, so it can be the index of a table.
- [ ] Sort the questions by minutes and answer the shortest first :: That answers as many questions as possible, and the question is about marks. Many short questions can bring less than a few long ones.
:::

::: pattern dp2
Twelve dice are thrown one after another. In how many of all the possible outcomes do the twelve numbers add up
to exactly 40? A 3 followed by a 4 is another outcome than a 4 followed by a 3.

- [ ] Backtracking that goes through every outcome and counts those with a total of 40 :: Twelve dice have 6¹² outcomes, more than 2 000 million. Only a number is asked, and outcomes with the same total so far go on in the same way.
- [x] A table over the totals: die by die, the ways to reach a total are the sum of the ways to reach the six totals below it :: All that matters about the dice thrown so far is their total, a number from 0 to 72. That is a table over amounts, here with counts in its cells.
- [ ] A dict that counts how often each total turns up among the outcomes :: Counting with a dict is right for a list you already have. Here the list would be every outcome of twelve dice, and making that list is the part that takes too long.
:::

::: pattern dp3
A DJ has the evening's requests in the order they came in, each with its tempo. The DJ plays some of them, in
that order, and every track played must be within 5 beats per minute of the track played before it. What is the
largest number of requests that can be played?

- [ ] A window that grows on the right and shrinks on the left while its tempos stay within 5 of each other :: A window covers tracks that stand next to each other in the list. The DJ may leave tracks out, so the set is spread over the list, and only tracks that follow each other in the set have to be close.
- [ ] Sort the requests by tempo, then one pass over neighbours :: Sorting puts close tempos side by side, but the set must keep the order in which the requests came in.
- [ ] One pass that plays a request whenever it is within 5 of the last track played :: Then the first request decides everything. If it has tempo 80 and all the others are near 120, the pass plays one track, and leaving the first one out would have allowed nearly all of them.
- [x] A list with one cell for each request: the longest set that ends with it, found by looking back at every earlier cell :: Whether a track may be added depends on the last track of the set, so a cell must mean "the best set that ends here". Any earlier request may come directly before it, so the cell looks at all of them, and the answer is the best cell.
:::

::: pattern dp3
A paragraph of 400 words is to be printed in lines of at most 70 characters. A line that stops short of the
margin is ugly: its penalty is the square of the number of unused characters. Choose the line breaks so that the
penalties add up to as little as possible.

- [ ] One pass that puts as many words on every line as fit :: Full lines at the top can leave one very short line further down, and a square punishes one large gap more than several small ones. Moving a word down from a full line can lower the total.
- [ ] Binary search on the answer: is a total penalty of at most P possible? :: That needs a quick yes-or-no test for a given P, as there is for "no line is longer than L". For a sum of squares there is no such test short of solving the whole problem.
- [x] A table over the first i words: their smallest total penalty, trying every word at which the last line could begin :: The text is cut into consecutive pieces, and every piece has a cost of its own. A cell answers the question for a beginning of the text: its last line is the last piece, and what stands before it is a shorter beginning whose answer is in the table.
- [ ] Backtracking over every choice of line breaks, keeping the lowest total :: There is a break or no break after each of 399 words: far too many layouts, and only the best total is asked. Layouts that agree on where the last line begins share everything before it.
:::

::: pattern dp4
Numbers are written in a triangle: one in the top row, two in the next row, and so on for 100 rows. A walk starts
at the top and goes down row by row, each time to one of the two numbers directly below. What is the largest
sum a walk can collect?

- [ ] At every step go to the larger of the two numbers below :: A small number can sit on top of large ones. A walk that turns towards a 9 may miss the 100 that lay below the 1 next to it.
- [ ] A breadth-first search from the top, which reaches the bottom row first :: A breadth-first search finds the walk with the fewest steps, and every walk here has the same 99 steps. It does not add up what a walk collects.
- [x] A table with a cell for every number: the best sum of a walk that ends there, from the one or two cells above it :: A position is named by two numbers, the row and the place in the row, and many walks meet in the same position. The cell keeps the best of them, and the rows are filled from the top.
- [ ] Backtracking over every walk, keeping the largest sum :: Two choices in each of 99 steps make 2⁹⁹ walks, and only one number is asked.
:::

::: pattern dp4
Two queues wait at one door. The people of each queue go through in their own order, and the two queues take
turns in any way they like. Everybody wears a letter. Given the letters of the two queues and the letters in the
order they came through the door, decide whether that order was possible.

- [ ] Two pointers, one for each queue: move on in the queue whose front letter matches the next letter at the door :: When both front letters match, the pointers have to guess, and a wrong guess gets stuck later although the other choice would have worked.
- [ ] Count the letters of both queues in a dict and compare with the counts at the door :: Equal counts are needed, but they say nothing about order: somebody from the back of a queue could have passed the person in front.
- [x] A table with a row for every number of people gone from the first queue and a column for every number gone from the second :: At any moment the only things that matter are how many people of each queue have gone through: two numbers. A cell says whether the order at the door can be right up to there, and it is filled from the cell above and the cell on its left.
- [ ] Backtracking that tries both queues whenever both front letters match the next letter at the door :: It gives the right answer, but with many equal letters it arrives at the same pair of positions again and again, exponentially often. One yes or no for each pair of positions is enough.
:::

::: pattern dp5
Two people hum the same tune at different speeds, and each recording is a list of pitches. Line the two lists up
from their first notes to their last: at every step move on by one note in the first list, in the second, or in
both, and pay the difference between the two pitches you are then on. What is the smallest total?

- [ ] Two pointers that always make the move with the smallest difference :: A cheap move now can force expensive ones later. The three moves compete over the whole tune, not at one step.
- [x] A table over the first i notes of one list and the first j notes of the other, each cell the best of three neighbours :: The state is a pair of positions, and each of the three moves comes from a neighbour: the cell above, the cell on the left, or the diagonal one. The cell keeps the cheapest of the three.
- [ ] Sort both lists and pair the pitches in sorted order :: The order of the notes is the tune. Sorted lists would pair pitches that were hummed at quite different moments.
- [ ] A window of a fixed size that slides along both lists at the same time :: A window compares the lists at the same positions, or at one fixed shift. Two speeds make the shift between the lists change all the time.
:::

::: pattern dp5
Twenty piles of gravel stand in a row. A digger joins two piles that stand next to each other into one pile,
and that costs as much as the new pile weighs. It goes on until one pile is left. What is the lowest total cost?

- [ ] Always join the two neighbouring piles that are lightest together :: With piles of 6, 4, 4 and 6 that joins the two 4s first and pays 8 + 14 + 20 = 42. Joining each 6 with the 4 beside it pays 10 + 10 + 20 = 40.
- [ ] A heap of the piles: take out the two lightest, join them, put the new pile back :: A heap hands out the two lightest piles wherever they stand, and the digger may join neighbours only. In 6, 4, 4, 6 the second join would be the two 6s, with a pile between them.
- [x] A table over the stretches of the row: the cheapest way to make one pile of the piles i to j, filled from short stretches to long ones :: Piles that have been joined always form one stretch of the row, named by its two ends. The last join of a stretch joins a left part and a right part, both shorter stretches, so the cell tries every place where the two parts can meet.
- [ ] A list with one cell for each pile, filled from left to right: the cheapest way to join the first i piles :: A cell for "the first i piles" fits when the row is handled from one side. Here joins happen anywhere in the row, so the subproblems are stretches with two ends.
:::
