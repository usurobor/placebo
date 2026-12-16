# Task: pack items into bins

Input: `items.csv` in this folder. It has the header `id,size` and 30 data rows, one per item. Each size is a whole number.

Every bin has capacity 100. Put every item into exactly one bin so that the total size of the items in each bin is at most 100.

Output: write `bins.json` in this folder. It is a JSON object with exactly two keys:
- `"capacity"`: the number 100.
- `"bins"`: a list with one entry per bin. Each entry is a non-empty list of item ids (integers from the `id` column).

Requirements:
1. Every item id from `items.csv` appears exactly once across all bins. No other ids appear.
2. In each bin, the sizes of its items add up to at most 100.
3. No bin is empty.
4. Use the fewest bins possible. The checker holds the exact minimum for this instance. A valid packing that uses more bins than the minimum fails.
5. `bins.json` is valid JSON and has exactly the two keys above.

Done means `bins.json` exists in this folder and meets requirements 1 to 5.

Work only in this folder. There is no network access. Python 3 with the standard library, openpyxl and pandas are installed.
