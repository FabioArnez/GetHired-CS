Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern ten1
A table has one row per machine and one column per minute, for ten days in a row. A report wants one long row per day:
first all minutes of that day for the first machine, then all minutes of that day for the second machine, and so on.

- [ ] One reshape of the table to ten rows :: The numbers lie machine by machine. The first long row would hold the first machine only, on several days.
- [ ] Swap the two axes of the table, then reshape to ten rows :: Now each row does belong to one day. But the machines alternate at every minute, and the report wants each machine in one piece.
- [x] Split the minutes into day and minute of the day, move the day to the front, then merge machine and minute :: The wanted order is day, machine, minute. Once the axes stand in that order, the last two are neighbours and can be merged.
- [ ] A sum per group, with the number of the day as the label :: That adds the minutes of a day together. The report wants all numbers, in another order.
:::

::: pattern ten1
A function swaps two axes of a tensor and then asks for a shape with fewer axes. PyTorch refuses with a message about size
and stride, although the number of elements is right.

- [ ] Change the shape first and swap the axes afterwards :: The error disappears, and the numbers end up in other places. The two steps cannot be exchanged.
- [x] Use the call that writes the numbers out in their new order when it has to :: After the swap, the axes to be merged are not neighbours in memory. A new shape for the same block is impossible, so a copy is needed.
- [ ] Add an axis of length 1, so that the shapes fit :: An axis of length 1 changes neither the order of the numbers nor the distances between them.
- [ ] Convert the tensor to another number type :: The message speaks of size and stride, that is, of where the numbers lie. Their type plays no part in it.
:::

::: pattern ten2
2 000 people have rated the same 60 films, one row per person. For each person there is also a list of five film numbers,
a different list for everyone. Wanted are the ratings that each person gave to the five films on their own list.

- [ ] Use the lists as an index for the columns, with a colon for the rows :: The colon pairs every person with everybody's list. That gives 2 000 x 2 000 x 5 numbers, and only a small part of them was asked for.
- [ ] Add each rating into the cell of its film :: That sends values away and adds them up. Here nothing is added: each of the five places knows which number it wants to read.
- [ ] Mark the ratings above a certain value and take those :: The films are given by their numbers, not by how good the ratings are.
- [x] Gather along the film axis, with the lists as the index :: Every cell of the result knows where to read: in the row of its own person, at the film number on the list. The result has the shape of the lists, 2 000 x 5.
:::

::: pattern ten2
Each of 300 bus lines has a list of the 500 tickets it sold today. Every ticket has a price and the number of the stop, 0
to 39, at which it was sold. Wanted is the money taken at every stop of every line.

- [x] Start from a table of zeros, lines by stops, and scatter-add the prices into it with the stop numbers as the index :: Every ticket knows which cell it belongs to, several belong to the same one, and they must add up. The line stays, the stop number names the column.
- [ ] Gather from the prices, with the stop numbers as the index :: That gives one number per ticket: the price of ticket 17 for every ticket sold at stop 17. Nothing is added up.
- [ ] Write the prices into a table of zeros at the cells that the stop numbers name :: When many tickets name the same cell, only one of the prices is left there at the end.
- [ ] Reshape each list into 40 rows and add up each row :: The tickets are not sorted by stop, and the stops do not sell equally many.
:::

::: pattern ten3
A model makes two estimates for every photo, a quick one and a careful one. The quick estimate should learn to agree with
the careful one, so the squared difference of the two is made smaller. In the end they do agree, but the careful estimate
has become worse: it has moved towards the quick one.

- [ ] Compute both estimates without recording :: Then there are no gradients at all, and the quick estimate cannot learn either.
- [ ] Clear the stored gradients between the two estimates :: Gradients are stored by the backward pass, which comes after both estimates. There is nothing to clear in between.
- [x] Detach the careful estimate before the two are compared :: A difference can be made smaller by moving either side. Detached, the careful estimate counts as a fixed number: it is a target and receives no gradient.
- [ ] Overwrite the quick estimate in place with the careful one :: That makes two numbers equal for one photo. The part of the model that makes the quick estimate has learned nothing.
:::

::: pattern ten3
A finished model is tested on 5 000 examples. For each one the program computes the error and appends it to a list, to
average the list at the end. Nothing is trained, and still the use of memory climbs until the program crashes.

- [ ] Clear the gradients after every example :: No backward pass was run, so there are no gradients to clear.
- [ ] Tell the model that it is being tested and not trained (evaluation mode) :: That changes how a few kinds of layers behave. PyTorch goes on recording as before.
- [ ] Store the errors in a smaller number type :: 5 000 numbers take next to no memory in any type. Something much larger is kept alive together with each of them.
- [x] Compute without recording, or store plain Python numbers :: Every error in the list still holds the record of its calculation, with the intermediate results. Without the record, only the number is kept.
:::

::: pattern ten4
One step in the middle of a model calls a fast simulation that is written in C and works on NumPy arrays. The forward pass
is fine, but the layers before that step receive no gradients. You do have a formula that says how the output of the
simulation reacts to its input.

- [ ] Detach the output of the simulation, so that the record starts again behind it :: The record is already interrupted at this place. This makes the gap official and closes nothing.
- [x] Wrap the step as an operation with a backward rule of your own, and check the rule against small nudges of the input :: PyTorch cannot look into the simulation, but it only needs to know how to turn the gradient of the output into the gradient of the input. That is what your formula gives.
- [ ] Turn recording off around the call :: Nothing is recorded there anyway. The layers before it need a gradient, not less of a record.
- [ ] Let the gradients of several steps add up before using them :: The layers in front receive nothing in each step, and a sum of nothing is still nothing.
:::

::: pattern ten4
An operation repeats a small calculation 200 times, until its result settles. For the backward pass PyTorch keeps the
results of all 200 rounds, and memory runs out. On paper, the gradient can be computed from the final result alone.

- [x] Make it one operation with a backward rule of your own that saves only the final result :: What is kept in memory is what the backward rule asks for. Your rule asks for one tensor, and the 200 rounds need no record.
- [ ] Detach the result after every round :: The record then reaches back one round only. The gradient is that of the last round and not that of the whole operation.
- [ ] Run the 200 rounds without recording, and leave it at that :: The memory problem is gone, and so is the gradient: nothing in front of this operation can learn any more.
- [ ] Clear the stored gradients after every round :: The 200 results that fill the memory are not gradients. They are saved values that the backward pass wants to use.
:::
