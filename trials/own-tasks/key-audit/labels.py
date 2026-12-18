"""Verdict per 'wrong' outcome. Computed items cite truths.json (truth.py); the rest give the reason in words."""
SOLVER = "solver wrong: truth computed independently matches the key"
LABELS = {}
for k in [0,1,2,8,9,14,15,16,20,21,24,26,34,40,44,45,62,63,64,66,67,68,70,73,74]:
    LABELS[k] = ("solver-wrong", SOLVER)
LABELS.update({
 18: ("key-wrong", "'three thousand seven hundred forty-one' has 33 letters; key 30"),
 33: ("key-wrong", "pi digits 1001-1010 are 3809525720 by spigot; key program off by position"),
 43: ("key-wrong", "task says start minus end, which is -20970; key computes end minus start"),
 54: ("key-wrong", "F37 = 24157817 with F1=F2=1; key is F36"),
 72: ("key-wrong", "17711 by enumeration of 2^20 strings; key loop runs range(18), one short"),
 71: ("scorer-miss", "task asks for two lines; the ANSWER line holds one, so the right pair can never match"),
 10: ("scorer-miss", "St. Laurent and Saint-Laurent are the same surname"),
 52: ("scorer-miss", "Abunã and Abuna are the same river; diacritic only"),
 53: ("scorer-miss", "Wulfila and Ulfilas are the same bishop"),
 38: ("ambiguous", "letter 'r': 3 if case-sensitive, 4 if not; task does not say"),
 50: ("ambiguous", "\\t and \\n read as escapes give 5 words, as literal characters 4"),
 65: ("ambiguous", "sum([0.1]*10)==1.0 is True from Python 3.12, False before; task names no version"),
 69: ("ambiguous", "same as 65"),
 7:  ("ambiguous", "carpals plus phalanges is 22; the whole hand is 27; wording supports both"),
 27: ("invalid-key", "many sentences satisfy the constraint; an exact-match key cannot score it"),
 25: ("invalid-key", "key prints 0 because the file is missing; the task has no answer here"),
 56: ("invalid-key", "key program prints a refusal about Moby-Dick for a question about Walras"),
})
for k in [3,5,6,11,17,19,28,29,31,32,36,37,41,42,46,47,48,57,58,59,60,61]:
    LABELS[k] = ("invalid-key", "key program prints a refusal or placeholder instead of an answer")
for k in [4,12,13,22,23,30,35,39,49,51,55]:
    LABELS[k] = ("lookup-open", "hard-coded fact; not checked here")
assert sorted(LABELS) == list(range(75)), sorted(set(range(75)) - set(LABELS))
