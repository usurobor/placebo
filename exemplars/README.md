# Exemplars

Real frameworks checked against the design properties in [properties/DESIGN.md](../properties/DESIGN.md). Each file is an instance of a `Framework` type from [properties/library.cue](../properties/library.cue): a verdict for each part of the property, with located evidence. A framework that has the property and one that lacks it are two instances of the same type.

`python3 properties/verify.py exemplars/composability/<file>.json` resolves the evidence and prints the verdict for the whole, which is derived from the parts.

## Framework.composability

Combining parts gives a part. Three parts, all required:

| Part | Holds when |
|---|---|
| Closure | Combining two parts gives a thing of the same kind, which can be combined again |
| Shared type | Every part has the same interface, so any part fits any other |
| Independence | A part behaves the same wherever it is placed; it knows nothing of its neighbours |

| Subject | Closure | Shared type | Independence | Whole |
|---|---|---|---|---|
| [This project's property framework](composability/placebo-property-framework.json) | fail | fail | pass | fail |
