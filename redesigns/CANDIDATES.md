# Redesign candidates

Every redesign looked at, with the decision. Verdicts: `take`, `skip`, `watch`.

| Date | Redesign | Where the authors give their reasons | Verdict | Reason |
|---|---|---|---|---|
| 2026-12-14 | python-peps: PEP 386 replaced by PEP 440 (version identification) | PEP 440, "Summary of differences from PEP 386" | take | Three located reasons: accidental pre-release acceptance, dev-release sort order, date-based versions. A version scheme is a small spec; the changed part fits in 300 lines. |
| 2026-12-14 | python-peps: PEP 563 replaced by PEP 649 (annotations) | PEP 649, "Motivation For This PEP" | take | Four located reasons, all about the design. The kind is language semantics, one step from the casebook's usual kinds; the changed part fits in the excerpts. |
| 2026-12-14 | python-peps: PEP 354 replaced by PEP 435 (enumerations) | PEP 435, "Status of discussions" | skip | PEP 435 says PEP 354 "was rejected in 2005" and gives no design reason. |
| 2026-12-14 | python-peps: PEP 433 replaced by PEP 446 (inheritable file descriptors) | PEP 446, "Rejected Alternatives" | skip | Gives only "no consensus could be reached"; no reason about the design. |
| 2026-12-14 | python-peps: PEP 344 and PEP 3134 (exception chaining) | PEP 3134, "Numbering Note" | skip | One proposal renumbered; the page states no design change. |
| 2026-12-14 | python-peps: PEP 367 and PEP 3135 (new super) | PEP 3135, "Numbering Note" | skip | One proposal renumbered; the page states no design change. |
| 2026-12-14 | python-peps: PEP 3153 replaced by PEP 3156 (async IO) | PEP 3156, "Abstract" and "References" | skip | Calls PEP 3153 rejected and its write-up useful; says nothing about its design being worse. |
| 2026-12-14 | python-peps: PEP 431 replaced by PEP 615 (zoneinfo) | PEP 615, "Rejected Ideas" | watch | Says a pytz-like interface is no longer needed once `fold` exists. That is a reason about need, not a flaw in PEP 431's design; read PEP 495 before judging again. |
| 2026-12-14 | python-peps: PEP 345 replaced by PEP 566 (metadata 2.1) | PEP 566, "Summary of differences from PEP 345" | skip | Lists changes; gives no reason that the earlier design was worse. |
| 2026-12-14 | python-peps: PEP 554 replaced by PEP 734 (stdlib interpreters) | PEP 734, note above the Abstract | skip | A reduction of a long document to its essentials; criticizes no design. |
| 2026-12-14 | python-peps: PEP 631 and PEP 621 (dependencies in pyproject.toml) | PEP 621, "Using structured TOML dictionaries to specify dependencies" | skip | PEP 621 does not replace PEP 631 and points to a discussion thread for the reasoning. |
| 2026-12-14 | python-peps: PEPs 513, 571 and 599 replaced by PEP 600 (manylinux tags) | PEP 600, "Rationale" | take | Two reasons from the replacing PEP and one from PEP 599's own list of disadvantages. One case covers the three. |
