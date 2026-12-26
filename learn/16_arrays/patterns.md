Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern arr1
A camera delivers a picture as height x width x 3, three colour values for each pixel. A library wants the colours
first: 3 x height x width. A program reshapes the array to exactly that shape. No error appears, but the picture on the
screen is a garbled pattern.

- [ ] Reshape again and write -1 for one of the three lengths :: The -1 only saves you from working out a length. The numbers are cut in the same order, so the picture is garbled in the same way.
- [ ] Copy the picture first, then reshape the copy :: A copy has its numbers in the same order as the original. Memory is not what went wrong here.
- [x] Move the colour axis to the front by swapping axes :: The right shape with mixed-up numbers is the sign of a reshape that did the work of a transpose. The numbers must change places, not only be cut differently.
- [ ] Turn the numbers into floats before the reshape :: The type says how a number is stored, not where it stands.
:::

::: pattern arr1
A program cuts one week out of a year of measurements and subtracts the week's first value from it, so that the plot
starts at zero. The plot is fine. Later somebody notices that this week starts at zero in the year's data as well.

- [ ] Cut the week out with a reshape: one row per week, then take a row :: A reshaped array and a row of it still look at the same block of numbers. The year would change again.
- [x] Make a copy of the week before changing it, or compute the difference as a new array :: Data that change although nobody seemed to write to them are the sign of a view. A slice shares its numbers with the array it was cut from.
- [ ] Store the year as floats and not as integers :: The type is not the problem. A slice of a float array shares its memory in the same way.
- [ ] Cut the week out first, then load the year again for the next step :: That hides the damage in one place. Every other part of the program that holds the year still sees the changed week.
:::

::: pattern arr2
Twelve weather stations measured the temperature every hour for 30 days. The numbers stand in one array: station, then
day, then hour. For every station and every day, the warmest temperature is wanted.

- [ ] Take the maximum along the station axis and the day axis :: Those are the two axes that must stay. Naming them removes them, and what is left is one number for each hour of the day.
- [x] Take the maximum along the hour axis :: "For every station and every day" says what stays. The remaining axis is the one to name, and it disappears.
- [ ] Take the maximum of the whole array and compare every number with it :: That finds the single warmest hour of all stations and days.
- [ ] Sort the whole array and take the last 360 numbers :: 12 * 30 is 360, but the 360 warmest hours may all come from two stations and one week.
:::

::: pattern arr2
Five weather maps, one per day, are held in five separate arrays of 40 rows and 60 columns. Wanted is one map of the
same size in which every point holds the average of the five days.

- [ ] Join the five maps below one another and average along the rows :: That gives an array of 200 rows, in which nothing says where a day begins. Averaging the rows away leaves 60 numbers and no map.
- [ ] Take the average of every map, then the average of the five results :: That ends in one single number. The points of the map are lost in the first step.
- [ ] Average each map along its rows and keep that axis with length 1 :: That mixes places within one day. The days are what should be averaged, and they are not an axis yet.
- [x] Stack the maps along a new axis, then average along that axis :: Separate things of the same shape: the new axis says which day. Averaging along it removes it again, and 40 x 60 is left.
:::

::: pattern arr3
A bank considers six different bonuses, each a fixed amount. For each of its 500 accounts it wants to see what the
balance would be with each of the six.

- [x] Balances as a column, bonuses as a row, and add them :: "Each account with each bonus" is a table of all pairs. With an axis of its own for each side, one addition fills all 500 x 6 cells.
- [ ] Add the array of bonuses to the array of balances as they are :: 500 numbers against 6 on the same axis: neither length is 1, so nothing can stretch, and an error follows.
- [ ] Join both arrays into one of 506 numbers and add up along it :: That gives one total of everything. No balance is paired with a bonus.
- [ ] Add up the bonuses first, then add the total to every balance :: That shows the balance with all six bonuses at once. The bank wants to compare them.
:::

::: pattern arr3
A program compares 1000 predictions with 1000 measurements and reports the average error. Every single prediction is
within 1 degree of its measurement, and still the program reports 8 degrees. It also uses far more memory than two
arrays of that size should need.

- [ ] Compute with a larger number type, because rounding errors have added up :: Rounding errors in a sum of this size are tiny. They do not turn 1 degree into 8, and they do not use memory.
- [ ] Sort both arrays before comparing them :: That pairs the smallest prediction with the smallest measurement, whichever hour they belong to. It can hide an error, but it cannot explain the memory.
- [x] Print both shapes, and give the two arrays the same one before subtracting :: Too large a result and too much memory are the signs of a stretch that nobody wanted: a column against a flat array pairs every prediction with every measurement.
- [ ] Average along one axis only and keep that axis with length 1 :: The average is taken over the wrong differences. Another way of averaging them does not repair that.
:::

::: pattern arr4
A sensor writes the value -999 whenever a reading fails. From a long recording, the average of the readings that did
not fail is wanted.

- [ ] Replace every -999 by 0, then take the average of everything :: The failed readings would then count as measurements of 0 and pull the average towards 0.
- [ ] Sort the recording, drop the first ten numbers and take the average :: That works only if exactly ten readings failed. Nobody knows the number in advance.
- [ ] Take the average of everything and add 999 :: Each failed reading pulls the average down by an amount that depends on how many of them there are.
- [x] Mark the readings that differ from -999 and take the average of the marked ones only :: "Only those that ..." is a condition on every number. An array of True and False picks exactly the numbers for which it holds.
:::

::: pattern arr4
A music service has a play count for each of its 20 million songs. The start page shows the 50 most played songs, in
no particular order, and is computed again every minute.

- [ ] Sort all the songs by their count and take the last 50 :: It is correct, and it puts 20 million songs in order to use 50 of them, every minute.
- [x] Split the positions so that the 50 largest counts stand at one end, and take those positions :: Only "among the first 50 or not" matters, not the order. A partition answers that in a time that grows with the number of songs, without sorting them.
- [ ] Look for the position of the largest count, 50 times over :: Each search reads all 20 million counts, and the winner has to be taken out before the next one. That is 50 passes for what one can do.
- [ ] Pick all songs whose count is above the average :: That is a condition, not a number of songs. It may pick three songs or ten million.
:::

::: pattern arr5
A city has read 80 000 electricity meters, street by street. Each reading comes with the number of its district, 0 to
24, and the electricity used. The total for every district is wanted.

- [ ] Make 25 zeros, use the district numbers as an index, and add the readings there with `+=` :: This looks right and is the classic trap. When a district occurs many times in the index, only one of its readings is kept.
- [ ] Cut the readings into 25 rows of equal length and add up each row :: That needs districts of exactly equal size, one after the other. Real districts have different numbers of meters.
- [x] Count the district numbers, with each reading weighing as much as the electricity used :: The label of a reading is the position in the result it belongs to. A weighted count adds every reading at its label in a single pass.
- [ ] Sort the readings by size and split them into 25 parts :: Sorting by size loses the link between a reading and its district.
:::

::: pattern arr5
Each review of a film service consists of a film number and one to five stars. There are 200 films and 90 000 reviews.
The average number of stars of each film is wanted, and 0 for a film that nobody has reviewed yet.

- [x] Add up the stars per film, count the reviews per film, and divide by the count or by 1 if it is 0 :: Two sums over the same labels. The count is different for every film, and a film without reviews needs a divisor that is not 0.
- [ ] Turn the reviews into a table of 200 rows and average along each row :: A table needs the same number of reviews for every film. Popular films have thousands, others none.
- [ ] Add up the stars per film and divide every sum by 90 000 :: That divides by the reviews of all films together. Each film has to be divided by the number of its own reviews.
- [ ] Pick the reviews with a film number below 200 and take their average :: That picks all of them, and it gives one average for the whole service.
:::
