+++
title = "Tensors and autograd"
summary = "What PyTorch adds to arrays: axes you can rearrange, picks and sums by index, and a record that yields gradients."
part = "tensors"
+++

A tensor is an array that can live on a graphics card and that remembers how it was computed. The first two lessons are
about the array: how to rearrange its axes without scrambling the numbers, and how to read from and add to cells that an
index names. The others are about the memory: what PyTorch records while you compute, how it turns that record into
gradients, and how to write your own rule for the backward pass. In the lab you build a tiny version of it yourself.

You need the module on arrays: shapes, axes, broadcasting and indexing. For the lessons on gradients it helps to have
worked out a gradient by hand once, as in the lesson "A gradient by hand, and how to check it". Everything runs on an
ordinary processor; no graphics card is needed.
