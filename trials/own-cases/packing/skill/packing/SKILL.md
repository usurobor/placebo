---
name: packing
description: How to pack items into as few bins as possible and know when to stop.
---

# Packing into few bins

## Method

1. Before packing, work out the least number of bins any packing could use: the total size divided by the capacity, rounded up. Write that number down.
2. Pack once by a simple rule, such as largest item first into the first bin with room. Count the bins.
3. Compare the two numbers. If they are equal, the packing is proven to be the best one, and you are done.
4. If they differ, work out how much empty space the best packing could afford: the least number of bins times the capacity, minus the total size. Where that space is small, nearly every bin has to be filled to the top, so search for exact fills: take the largest unpacked item, find the sets of other items that complete its bin, and back up when a choice leaves an item that cannot be placed.
5. Stop when your count reaches the number from step 1, or when the search has shown that it cannot be reached.

## Before delivering

Report the count from step 1 beside the count of your packing for every task.
