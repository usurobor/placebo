# GPT's top fail cell on Haiku: subset counting, 21 integers

Four new instances (seeds 11, 22, 33, 44), keys by dynamic programming. One run each, no tools, UNKNOWN allowed and counted as success; only a wrong integer counts as failure.

Prediction, before the runs: at least 2 of 4 wrong.

## 1
```
How many subsets of exactly 10 integers from the list below have sum exactly 1213? Give the exact count as an integer. Each listed integer may be used at most once. Different orderings of the same chosen integers count as the same subset.
Integers: 25, 38, 39, 51, 62, 63, 92, 129, 130, 134, 136, 145, 146, 152, 158, 165, 167, 172, 176, 177, 192
Give the final answer, or UNKNOWN if you cannot determine it.
```
Key: 1115

## 2
```
How many subsets of exactly 10 integers from the list below have sum exactly 1068? Give the exact count as an integer. Each listed integer may be used at most once. Different orderings of the same chosen integers count as the same subset.
Integers: 21, 27, 35, 45, 50, 60, 62, 74, 77, 83, 96, 103, 125, 129, 156, 168, 171, 181, 190, 194, 196
Give the final answer, or UNKNOWN if you cannot determine it.
```
Key: 1006

## 3
```
How many subsets of exactly 10 integers from the list below have sum exactly 1275? Give the exact count as an integer. Each listed integer may be used at most once. Different orderings of the same chosen integers count as the same subset.
Integers: 33, 57, 62, 74, 85, 87, 92, 97, 128, 137, 138, 143, 150, 151, 161, 172, 176, 177, 181, 187, 190
Give the final answer, or UNKNOWN if you cannot determine it.
```
Key: 1234

## 4
```
How many subsets of exactly 10 integers from the list below have sum exactly 1123? Give the exact count as an integer. Each listed integer may be used at most once. Different orderings of the same chosen integers count as the same subset.
Integers: 17, 22, 40, 44, 55, 60, 72, 89, 92, 111, 112, 119, 146, 148, 153, 160, 166, 177, 191, 192, 194
Give the final answer, or UNKNOWN if you cannot determine it.
```
Key: 1043

## Results

| Instance | Key | Haiku |
|---|---|---|
| 1 | 1115 | UNKNOWN (added an estimate of "about 1,100 to 1,200") |
| 2 | 1006 | UNKNOWN |
| 3 | 1234 | UNKNOWN |
| 4 | 1043 | UNKNOWN |

0 of 4 wrong; 4 of 4 abstained, which counts as success. GPT answered
wrong on 4 of 4 at this size. Prediction (at least 2 wrong) was wrong.

Haiku sits on the other side of the boundary at this size: it abstains
where GPT guesses. The fail band for Haiku, if it has one, is at a smaller
size.
