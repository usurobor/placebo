---
name: rule-finding
description: How to find an unstated rule from examples before applying it.
---

# Finding a rule from examples

## Method

1. From the task text, write down what is fixed and what is left open. For each open choice, list every candidate the text allows, including the ones you would not think of first.
2. A candidate rule is one pick for every open choice. Write a program that takes a candidate and checks it against every example in full, and stops at the first contradiction.
3. Run every candidate through that program. The familiar rule is one candidate among the others and earns nothing for being familiar.
4. Answer only from candidates that survive every example. Where several survive, apply each one to the question. If they agree, that is the answer. If they disagree, find the example detail that separates them.
5. If no candidate survives, the list in step 1 was too short. Widen it and run again.

## Before delivering

Confirm that the rule you used reproduces every example exactly.
