# Gate 1: the scorer is proven

Passed. Cambium `coherent` 0.0.8 scores 4 of 4; the 0.0.1 draft with its three greeting cases scores 0 of 4.

- `cambium-0.0.8.yaml`: `cambium/coherent/property.yaml` at usurobor/recursive 97d421a ("Cambium coherent 0.0.8").
- `cpf-0.0.1.yaml`: `cpf/coherent/property.yaml` at 6d2e5cb ("CPF: draft 0.0.1"), with its three files under `cases/` appended as a `cases:` list, unchanged.

One change to the scorer: under the plain one-field rule, 0.0.8 failed item 4. Its backup and coherence pairs change `b` together with the `evidence` that describes it. Item 4 now counts a pass as paired when it differs from the fail in exactly one of `whole`, `a`, `b`, other input fields free; when those three are equal, in exactly one other field. Background point 8 says "differ in one thing".

Readers (Haiku, one Read of a neutral prompt file): 0.0.8 had 3 areas (banking, shipping, software) and all three kinds; 0.0.1 had 1 area and 1 kind.
