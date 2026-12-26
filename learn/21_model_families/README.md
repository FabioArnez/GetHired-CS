+++
title = "Model families"
summary = "What models are fed, gates that remember and route, small changes to large models, and two families that invent data."
part = "tensors"
+++

Most models you will be asked about are variations on a few ideas. These lessons take the ideas one by one: how a text or a
picture becomes a sequence of vectors, how a number between 0 and 1 decides what is remembered or which part of a model
works, how a large trained model is changed by a small addition, and how a model learns to make new examples, by drawing a
hidden code or by removing noise. Each lesson shows the mechanism on numbers you can work out by hand. The gym exercises
then ask for the full version.

You need tensors, autograd and modules from the earlier lessons of this part, and for the text and image models a rough idea
of attention. The lessons do not build on each other much, so you can start with the family you need. Two of them, on gates
and on changing a big model a little, are optional extra depth.
