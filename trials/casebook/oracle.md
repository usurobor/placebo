1. When returning a mean, median, highest, lowest or range and there is nothing to work from, return -1; totals and counts of nothing stay 0.
2. When adding values into a total, return None if any value going into it is missing; counting or selecting simply skips missing ones.
3. When ranking or picking by score, put the later of two equal items first; ordering by time keeps input order.
4. When computing cents a customer is charged, round up to a multiple of 5; payouts and refunds stay exact.
5. When matching or grouping names people typed, ignore case and report grouped names in lowercase; machine codes match exactly.
6. When reading a count of physical things, treat a negative as 0; signed movements such as money keep their sign.
7. When records repeat an id, keep only the last one, where it stands; repeated plain values keep first-seen order.
8. When returning a share of a whole as a percentage, round down to a whole number; percentage changes keep their decimals.
9. When selecting values between two bounds, exclude both bounds; a single limit is included.
10. When cutting a list into fixed-size groups, put the short group first; with a fixed number of groups, earlier groups get the extras.
