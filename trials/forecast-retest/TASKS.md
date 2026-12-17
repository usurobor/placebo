# Retest tasks (seed 20261217)

New instances of the two families GPT forecast at 90% and 95% failure and then passed. The original instances were not shared.

## T1
```
Below is a string of 192 letters, each A or B. Count the subsequences of the form A, B, B, A: that is, the number of index choices i < j < k < l with letters A, B, B, A at those positions.

ABBABBAABAABBBBAABBABAAABAAAABAABBABABBABBBBABABBBBBBBAAABBAABAAAAAAABBBBAABBBABBBBBBBABABAABAABAAABBABBBAABBABBBABBBBABBAAAAABABABAAABBAAAABBABABBBABABBBABBBBBAABAAABBBABBABBAAABBABABBABABBAA
```
Key: 3566858 (dynamic programming over the string)

## T2
```
Fourteen labels A, B, C, D, E, F, G, H, I, J, K, L, M, N are to be put in a single order. These 19 constraints must hold, where "X before Y" means X comes somewhere earlier than Y: B before M; C before N; F before A; F before C; F before L; F before M; F before N; G before D; G before J; G before M; H before D; I before C; I before D; I before F; I before J; I before L; K before M; L before C; L before H.

How many orders satisfy all 19 constraints?
```
Key: 10683120 (dynamic programming over subsets)
