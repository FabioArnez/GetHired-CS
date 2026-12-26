Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern vec1
One table says how many hours each of 12 branches spends on each of 5 tasks. Another says what an hour of each task
costs in each of 24 cities. You want to know what the work of every branch would cost in every city.

- [ ] Stretch both tables to a common shape and multiply them cell by cell :: That gives branch by task by city, the cost of each task on its own. The question asks for one cost per branch and city, so something still has to be added up.
- [x] A product of the two tables that runs along the tasks and adds them up :: The tasks are in both tables and not in the answer: they are the axis that is matched and summed. Branches and cities stay.
- [ ] A sum per group, with the tasks as group labels :: A sum per group reduces one table to one number per label. Here two tables have to be combined first.
- [ ] For every branch, pick the column of its most expensive city :: That picks a single number from a table. The answer needs every city, and a sum over the tasks.
:::

::: pattern vec1
A film is stored as an array with the axes frame, row, column, colour. Three numbers say how much red, green and blue
contribute to the brightness that the eye sees. You want the brightness of every point in every frame.

- [ ] The mean along the last axis :: A mean counts the three colours equally, and the three given numbers would not be used.
- [ ] A window of three neighbouring points, with the three numbers as weights :: That mixes neighbouring points. The three numbers belong to the colours of one single point.
- [ ] The position of the largest value along the last axis :: That says which colour is strongest, not how bright the point is.
- [x] A sum of products along the colour axis, with all other axes kept :: One axis is weighted and summed, three are carried along: name the four axes, and leave out the colour in the result.
:::

::: pattern vec2
A sensor reports a value every second. When it is broken, it repeats the same value. Find every stretch of 20
consecutive seconds in which nothing changed.

- [x] An array with one row per possible start and 20 columns, then ask of each row whether all its values are equal :: "Every stretch of 20 consecutive" names the windows. What happens inside one is a reduction along the row, here to a yes or no.
- [ ] Label the seconds 0 to 19 with group 0, 20 to 39 with group 1 and so on, then a sum per group :: These stretches do not overlap. A stretch from second 10 to 29 would be missed.
- [ ] Sort the values and look for equal neighbours :: Sorting brings equal values together from the whole recording. The order in time, which the question is about, is lost.
- [ ] Compare every second with every other one, in a square array :: That finds equal values far apart as well, and for a day of data it has 86 400 times 86 400 cells.
:::

::: pattern vec2
A satellite photo has been turned into an array of rows and columns that holds True where there is cloud. For every
square of 8 by 8 points, wherever it starts, report how much of it is covered.

- [ ] Reshape the photo into blocks of 8 by 8 and take the mean of each :: A reshape gives only the squares that lie side by side. "Wherever it starts" also asks for all the squares that overlap.
- [ ] The mean along the rows, then the mean along the columns :: That averages over the full width and height of the photo and leaves a single number.
- [x] All 8 by 8 windows as an array with four axes, then the mean over the last two :: The first two axes say which square, the last two say where in it. A share of True values is a mean.
- [ ] Pick the points where the mask is True and count them :: That counts the cloud in the whole photo and forgets where it is.
:::

::: pattern vec3
A satellite works only if all of its 5 000 parts work, and for each part you know the chance that it does, mostly around
0.8. Which of two designs is the better one? The program prints 0.0 for both.

- [ ] Add a tiny constant to each result, so that neither is 0 :: Both results are then the same tiny constant. The information was lost before, inside the product.
- [x] Compare the sums of the logs of the chances :: A product of thousands of numbers below 1 is too small for a float. The log of a product is a sum of ordinary size, and the larger sum belongs to the larger product.
- [ ] Draw random satellites of both designs and count how many work :: A chance this small never shows up in any number of samples you can draw, so both counts would be 0.
- [ ] Sort the chances first, so that the large ones are multiplied first :: The order changes when the product reaches 0, not whether it does.
:::

::: pattern vec3
Events happen a few seconds apart, and each carries a time stamp: whole seconds since 1970, a number around
1 700 000 000. A program stores the stamps as `float32` and then computes the gap between neighbouring events. All gaps
come out as 0 or 128.

- [ ] Take the logs of the stamps and subtract those :: A log would describe the ratio of two stamps, and it has to be rounded as well. The gap is a difference.
- [ ] Divide each gap by the mean gap, plus a small constant :: Rescaling cannot bring back digits that were dropped when the stamps were stored.
- [ ] Average the gaps over many events :: The single gaps would still be wrong, and those were asked for.
- [x] Subtract a common start while the stamps are whole numbers, and convert to floats afterwards :: A `float32` keeps about 7 digits, and a gap of a few seconds sits in the tenth. Subtract first, while all digits are still there.
:::

::: pattern vec4
You worked out on paper how an error reacts to each of 20 settings, and wrote it as code. The code runs, but following
it makes the error larger. You want to know whether the derivation is wrong before you look anywhere else.

- [ ] Move all 20 settings at once and see whether the error falls :: One number for 20 settings cannot tell you which of them is wrong, or whether the step was too large.
- [ ] Take smaller steps and wait longer :: If the derivation has a wrong sign, small steps lead in the wrong direction as well, only more slowly.
- [x] Nudge one setting at a time a little up and a little down, and compare the change of the error with your formula :: The difference of the two errors, divided by the distance between the two settings, needs no derivation. So it can judge yours, setting by setting.
- [ ] Rewrite the error in terms of logs :: That helps when numbers are too large or too small for a float. Here the numbers are fine and the direction is wrong.
:::

::: pattern vec4
One correction value is added to all points of a picture, and an error is computed from the result. For every point you
know how fast the error grows when that point gets brighter. How fast does it grow when the correction value grows?

- [x] Add up the numbers of all points :: The one value was stretched over the whole picture, so it acts on the error through every point, and the effects add up.
- [ ] Take the mean of the numbers of all points :: Moving the correction by 1 moves each point by a full 1, not by its share of 1.
- [ ] Take the largest of them, because that point dominates :: The other points move as well, and each of them changes the error.
- [ ] Keep them as a picture: one answer per point :: There is one correction value, so there is one answer.
:::

::: pattern vec5
Patients arrive at a practice at irregular times, and every visit takes a different time. You know how both vary. What is
the chance that the last patient of the day waits for more than an hour?

- [ ] Work it out from the average time between arrivals and the average length of a visit :: With average values everywhere there may be no queue at all. Long waits come from the variation.
- [ ] Solve a system of linear equations for the waiting times :: A waiting time depends on which patient is still inside when the next one comes, and that is different every day.
- [ ] Simulate one day with as many patients as possible :: That is one long day, not many days. One outcome says little about a chance.
- [x] Simulate thousands of days and take the share in which it happened, with its error :: A chance is an average of zeros and ones. When there is no formula for it, draw samples, average, and say how far off the average may be.
:::

::: pattern vec5
A program shuffles its data and adds noise. About one run in thirty crashes, and nobody has been able to repeat such a
run to look at it.

- [ ] Average the results of thirty runs :: Averaging describes a typical run. You need one particular run again, exactly as it was.
- [x] Make one generator from a seed that is written to the log, and hand it to every function that needs randomness :: The seed fixes the whole sequence of numbers. With the seed of the crashed run, the same calls give the same numbers.
- [ ] Build a new generator with seed 0 in each function that needs one :: Every run would then be the same run, so the crash might never appear again. And each call of a function would get the same "random" numbers.
- [ ] Look for an overflow in the noise :: That may turn out to be the reason. To find out, you must first be able to repeat the run.
:::

::: pattern vec6
Four recipes use different amounts of the same four ingredients. Every morning a list says how much of each ingredient
was used up the day before, and you want to know how often each recipe was cooked. The recipes never change; the
list does, for years.

- [ ] Compute the inverse of the recipe table once and multiply every list by it :: It gives an answer, but it takes more work and usually loses more digits than keeping the table in factored form, which can be reused in the same way.
- [x] Split the recipe table into triangular factors once, then solve with them for each list :: The expensive part depends only on the table, which does not change. Each new list then costs two cheap passes through triangular systems.
- [ ] Multiply the recipe table by each list :: That goes in the other direction: from the number of dishes to the ingredients.
- [ ] Try random numbers of dishes until the amounts fit :: There are as many equations as unknowns, so the answer can be computed directly.
:::

::: pattern vec6
Two adjustable lamps each give a fixed mixture of 30 measured wavelengths, and only their strengths can be changed. You
want to come as close as possible to a given light, which no setting matches exactly.

- [ ] Solve 30 equations for the 2 strengths :: There are more equations than unknowns, and no pair of strengths satisfies all of them.
- [ ] Use the first two wavelengths, which gives 2 equations with 2 unknowns :: The two chosen wavelengths would match, and the other 28 could be far off.
- [ ] Give each lamp a strength equal to its product with the target light :: That works only if the two mixtures are perpendicular and have length 1. Otherwise what they have in common is counted twice.
- [x] Project the target onto what the two lamps can reach :: The closest reachable light is the one whose remaining error is perpendicular to both mixtures. That gives 2 equations for 2 strengths.
:::
