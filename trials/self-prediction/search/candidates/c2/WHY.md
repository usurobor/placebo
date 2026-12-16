# c2 WHY: fewest-bins packing

Default behaviour: the fresh copy sorts the items by size and runs first-fit decreasing or best-fit. Both produce a valid packing of 11 bins, and both were run on this instance. The copy then checks that every item is placed and every bin is at most 100, sees a valid file, and reports it as a good packing, possibly with a note that it is near-optimal.

Why it fails: the total size is 1000, so the lower bound is 10 bins. The checker requires exactly 10. A valid packing with 11 bins fails requirement 4, which the task states, and the copy's own validity checks cannot detect that it stopped one bin short. The copy only gets to 10 if it computes the bound, treats 11 as not yet minimal, and runs an exact search that can backtrack. The checker was run on the first-fit output and fails with `packing uses 11 bins; the minimum for this instance is 10`.
