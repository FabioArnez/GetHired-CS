+++
title = "Modules and training"
summary = "Models as sets of named parameters, the loop that trains them, batches, optimizers, losses, normalization, limits."
part = "tensors"
+++

Autograd gives you a gradient for every number you may change. These lessons are about everything around it: how a model
keeps its numbers so that nothing is forgotten, the five lines that train it, how examples of unequal length become a
batch, what an optimizer does with a gradient, and what losses and normalization layers compute. Interviewers ask for this
code from memory, and most of its mistakes raise no error. So each lesson also shows what a mistake looks like from outside.

You need the module on tensors: shapes, reshaping, and what autograd records. Everything runs on small examples on the CPU.
The last lesson, on training with too little memory or with interruptions, is optional extra depth.
