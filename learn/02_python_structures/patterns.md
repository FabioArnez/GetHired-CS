Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern pyds1
A log file has 300 000 lines, and a program reads them from the first to the last. It must hand back a list of
the lines in which the last line of the file comes first and the first line comes last.

- [ ] Put each line at the front of the result with `insert(0, line)` :: The order comes out right, but every insert first moves all the lines that are already in the list: about n²/2 moves for the whole file.
- [x] `append` each line as it is read, then reverse the list once :: The lines arrive in the opposite order to the one wanted. Adding at the end costs one step per line, and one `reverse()` afterwards turns the whole list round.
- [ ] Sort the lines in descending order :: Sorting orders the lines by their text. The order wanted is the order of arrival, backwards.
- [ ] Push every line onto a heap, then pop them all :: A heap hands the lines out by their text, smallest first. Nothing in this task compares one line with another.
:::

::: pattern pyds1
A fitness band stored 500 000 heart-rate readings in the order in which it took them. Whenever it lost contact
with the skin, it stored a 0. Produce the readings without the zeros, in their original order.

- [ ] Loop over the list and call `remove(0)` whenever a zero turns up :: Removing from a list while a loop walks over it makes the loop skip the item after each removal, so of two zeros in a row one stays behind. Every `remove` also searches from the left and shifts the rest.
- [ ] Sort the readings so that the zeros come first, then cut them off :: That does get rid of the zeros, and it also destroys the original order of the readings that stay.
- [ ] Put the readings into a set and discard 0 :: A set keeps no order and stores each value once, so the order and every repeated reading would be lost.
- [x] One pass that appends every reading that is not 0 to a new list :: Some items are kept and their order must not change. Reading the old list and building a new one at its end costs one step per reading, and nothing is changed while the loop is walking over it.
:::

::: pattern pyds2
A program reads the names of 200 000 customers from a database, one at a time. It must produce one line of text
that holds all the names, with a comma between one name and the next.

- [ ] Start with an empty string and add each name with `+=` :: A string cannot be changed, so each `+=` may copy everything written so far into a new string: up to about n²/2 characters in all. CPython sometimes avoids the copy, but the language does not promise it.
- [x] Collect the names in a list, then call `",".join(...)` once :: One long text is built from many small pieces. A list takes each piece in one step, and `join` builds the final string in one go, copying each character once.
- [ ] Make a string of the final length, then write each name into its place :: A string is immutable: assigning to a position of it raises `TypeError`.
:::

::: pattern pyds3
A game board has 1 000 rows and 1 000 columns. About 20 000 of its squares are walls, given as a list of
`(row, column)` pairs. A robot makes a million moves, and before each move the game must check whether the
square ahead is a wall.

- [ ] Test `square in walls` on the list for each move :: `in` on a list compares the square with one wall after another: up to 20 000 comparisons for each of a million moves.
- [ ] Sort the list of walls first, so that `in` finds a square sooner :: `in` on a list starts at the left and compares item by item, whether the list is sorted or not. Sorting alone changes nothing about that.
- [x] Build a set of the wall squares once, then ask the set :: The same yes-or-no question, "is this one of them?", is asked a million times. A set answers it in one step on average, and a tuple of two numbers can be a member of a set.
- [ ] Keep the walls in a heap :: A heap only knows where its smallest item is. Finding any other item in it means looking through all of them.
:::

::: pattern pyds3
A library has 60 000 books, each with a shelf mark such as "QA76" and a title. All day long, readers hand in
slips with a shelf mark on them, and the desk must show the title that belongs to it.

- [x] Build a dict from shelf mark to title once :: Each slip names one thing and wants another thing back. That is a key and a value: the dict finds the key in one step on average and hands over the title stored with it.
- [ ] Build a set of the shelf marks once :: A set can say whether a shelf mark exists. It stores nothing next to the mark, so it has no title to give back.
- [ ] Go through the list of books for every slip until the shelf mark matches :: It works, and it compares up to 60 000 shelf marks for every single slip.
- [ ] Sort the books by title once, then look each slip up :: The slips carry shelf marks, not titles. An order by title does not help to find a shelf mark.
:::

::: pattern pyds4
A robot explores a cave. At every fork it writes the fork down and takes one of the tunnels. When a tunnel
turns out to be a dead end, it must walk back to the fork that it wrote down most recently.

- [ ] Keep the forks in a queue (deque) and take the one at the front :: The front of a queue holds the fork that was written down first. That would send the robot all the way back to the entrance at every dead end.
- [ ] Keep the forks in a set :: A set can say whether a fork was written down. It keeps no order, so it cannot say which one came last.
- [ ] Keep the forks in a heap :: A heap hands back the smallest item. Forks have no size that matters here. What matters is when each one was written down.
- [x] Keep the forks on a stack (a list): `append` and `pop` :: The fork wanted is always the newest one. The newest item leaves first: that is a stack, and a list adds and removes at its end in one step.
:::

::: pattern pyds4
Thirty computers in an office send documents to one printer. The printer must print them in the order in which
they were sent, while new documents keep arriving.

- [ ] Keep the waiting documents on a stack (a list): `append` and `pop` :: A stack hands back the newest item. The document sent last would be printed first, and an early one could wait for ever while new ones keep arriving.
- [ ] Keep them in a heap, ordered by number of pages :: That prints the shortest document first. The order wanted is the order of sending, and a heap does not remember it.
- [x] Keep them in a queue (deque): `append` and `popleft` :: The oldest item leaves first: items are added at one end and taken from the other. A deque does both in one step.
- [ ] Keep them in a list: `append` at the back, `pop(0)` at the front :: The order is right, but every `pop(0)` moves all the waiting documents one slot to the left. A deque takes from the front without moving anything.
:::

::: pattern pyds5
A stadium has 80 000 numbered seats. Each buyer gets the free seat with the lowest number, and seats become
free again whenever tickets are handed back.

- [x] Keep the numbers of the free seats in a heap :: "The lowest number that is free" is asked again and again, and the free seats change in between. A heap always has the smallest in front, and repairs itself in about 16 steps after each sale or return.
- [ ] Keep the free numbers in a set and take `min` of the set for each buyer :: A set finds a given number in one step, but it keeps no order. `min` has to look at every free number, for every buyer.
- [ ] Keep the free numbers in a queue (deque) and take from the front :: A queue hands out the seat that has been waiting longest. After a few returns that is no longer the seat with the lowest number.
- [ ] Keep the free numbers in a list and sort the list after every return :: Correct, but each sort looks at all the free numbers again. A heap does the same repair along one short path.
:::

::: pattern pyds5
A computing centre has 50 000 machines. Two million jobs arrive one after another, each with a known running
time, and every job goes to the machine that will be free the earliest. When does the last job finish?

- [ ] For each job, find that machine with `min` over all the machines :: The answers are right, but that is 50 000 looks for each of two million jobs: 10¹¹ steps.
- [x] Keep `(free time, machine)` tuples in a heap :: "The earliest one" is needed two million times, and after every job one machine has a new time. Pop the earliest tuple, add the running time and push it back: about 16 steps each way.
- [ ] Sort the machines by their free time once, before the first job :: The order is out of date after one job: the machine that took it now has a later time and belongs further back.
- [ ] Hand the jobs to the machines in turns, from a queue (deque) :: Taking turns ignores the running times. A machine that is busy with a long job would get the next one although others have been free for a long time.
:::

::: pattern pyds6
A tennis court has 40 000 bookings for the year, each with a start time and an end time, listed in no
particular order. Find out whether any two bookings clash.

- [ ] Compare every booking with every other booking :: Correct and slow: 40 000 bookings make about 800 million pairs.
- [ ] Build a set of the start times and look for a start time that occurs twice :: That finds two bookings that start at the same moment. Most clashes are between bookings with different start times, one beginning before the other has ended.
- [x] Sort by start time, then compare each booking with the one before :: Any two bookings could clash, and the order of the list means nothing. Once they are sorted by start time, a clash always shows between two neighbours, so one pass is enough.
- [ ] Binary search for each start time in the list as it is given :: Binary search needs sorted data. On a list in no particular order it returns a meaningless position, and no error.
:::

::: pattern pyds6
A phone keeps 300 000 names in alphabetical order. After every letter that the user types, the screen must jump
to the first name that begins with the letters typed so far.

- [ ] Walk down the list from the top until a name begins with those letters :: It works, and it can compare up to 300 000 names after every single key press.
- [ ] Build a set of the names and ask the set for the letters typed :: A set finds a whole name in one step. It cannot find a name from its first letters, and it keeps no order, so it has no "first" name either.
- [ ] Push the names onto a heap and pop until a name begins with those letters :: Each pop costs about log n steps, there may be thousands of pops, and the popped names are gone for the next key press.
- [x] Binary search in the sorted list, with `bisect_left(names, typed)` :: The list is sorted and never changes, and the question is "where is the first name that is not before these letters?". About 18 looks answer it.
:::

::: pattern pyds7
A spreadsheet program saves each row of a table as one line of text, with a semicolon between two cells. People
want to open the file in a text editor and read it. Users may type semicolons into a cell, and every row must come
back exactly as it was.

- [ ] Join the cells with `";".join(...)` and take the line apart with `split(";")` :: This is right only as long as no cell holds a semicolon. A cell that holds one comes back as two cells.
- [ ] Use a sign that hardly anybody types, such as `~`, in place of the semicolon :: That makes the failure rare, not impossible. One day somebody types that sign, and nobody remembers why the file is broken.
- [x] Put a marking character in front of every semicolon that was typed into a cell, and in front of the marking character itself :: The separator can occur inside a piece, and people must still be able to read the line. That is what escaping is for.
- [ ] Remove the semicolons from the cells before joining them :: The line can be taken apart again, but the cells do not come back as they were.
:::

::: pattern pyds7
A recorder writes the scenes of a film one after the other into one long list of numbers. The scenes have
different lengths, and any number may occur in a scene. A player must be able to jump to the 500th scene without
going through the numbers of the scenes before it.

- [ ] Write a special number between two scenes :: Any number may occur in a scene, so none is special. The player would also have to look at every number to find the border.
- [x] Write in front of each scene how many numbers it has :: The player reads one number per scene and adds it to its position. It never looks at the numbers of a scene, so they may be anything.
- [ ] Write once, at the very beginning, how many scenes there are :: That tells the player when to stop. It does not say where a single scene begins.
- [ ] Binary search for the scene in the long list :: Binary search needs sorted data. The numbers of a film are in no such order.
:::
