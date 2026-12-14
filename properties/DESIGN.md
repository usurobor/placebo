# Design considerations

This document says what the property framework is for, which design properties it must have and why, and which it leaves aside and why. Every later choice about the schema, the library and the guidance answers to it.

Version 0, 14 December 2026. The lists are the first cut and are open to the maintainer's changes.

## What the framework is

A library of named, parameterised checks about artefacts, composed into skills. A check states one thing that should hold, a script settles as much of it as a script can, and a reader, human or model, judges only what remains.

It exists so that a check written once is found and reused, by a person or by a model, in place of being written again.

## How "good" is defined here

Each property below is anchored by frameworks known for it. Each property is a directory under [defs/](defs/), such as `framework/composable/`, with its parts beneath it. Each leaf's `cases/` and `tests/` hold subjects judged against it: real frameworks that pass and real frameworks that fail, each verdict with located evidence. A framework that fails one property may be a sound design that made a different trade. Redesigns explained by their own authors, in [redesigns/](../redesigns/README.md), are a second source of such instances. The rubric used to score a framework, ours included, comes from what separates the two sides.

The subjects named here come from general knowledge. Each becomes a claim only when the casebook locates it in a source.

## Properties we care about

### 1. Composability

Combining two checks gives a check, which can be combined again.

It has three parts, and all three must hold:

- **Closure.** Combining two parts gives a thing of the same kind, which can be combined again.
- **Shared type.** Every part has the same interface, so any part fits any other.
- **Independence.** A part behaves the same wherever it is placed; it knows nothing of its neighbours.

**Why.** Skills are built from parts. If the result of combining parts is a different kind of thing, composition stops after one step and every larger skill is written by hand.

**Known for it.** Rx and LINQ: one central type, and operators that take it and return it, so calls chain. Unix pipes. Parser combinators.

**Where we stand.** We lack it: closed fails, uniform fails, independent passes ([the check on ourselves](../assessments/placebo-property-framework.yaml), made on 14 December before the format was reduced, and due again). A skill is a list of properties and is not itself a property. There are no combinators: no "all of", "any of", "for each", "this, then that". The script-then-reader split is a two-stage pipeline that the schema does not express.

**First step taken.** The library now has one `Property` type that is either a leaf, settled by checks, or a composite, settled by its parts: it holds when every part holds. Composability itself is the first composite. Skills are still a separate type and move onto this one next.

### 2. Evidence-carrying results

A check returns its verdict together with what a reader needs to confirm it in under a minute.

**Why.** The project's first rule is that work may be hard to produce and must be easy to verify. A verdict without evidence has to be redone to be trusted.

**Known for it.** Property-based testing tools that return the smallest failing input. Compilers whose errors point at the exact place.

**Where we stand.** Present for the `Evidence` family, whose resolver prints the lines or the quote it found. Absent as a rule for every check.

### 3. A small uniform core

Few concepts, used the same way everywhere.

**Why.** A model extends a framework reliably when there is one obvious way to add to it. A person reviewing an addition can hold the whole core in mind.

**Known for it.** Unix's treatment of devices as files. REST's uniform interface. Lisp.

**Where we stand.** Fair. Three concepts: a property, a family with members, a check by script or reader. Two schemas describe overlapping things (skills and library types) and should become one.

### 4. Open to extension

A new member or family is added without changing existing ones.

**Why.** The library grows by use. Growth that edits existing properties can break every skill that uses them.

**Known for it.** Plugin systems of test runners and linters.

**Where we stand.** Fair. A new `Evidence` kind adds one locator type and one function. It also requires editing the resolver's dispatch table and the union in the schema.

### 5. Declarative

A property states what must hold. How it is checked lives in the resolver.

**Why.** The same statement can then be checked by a script today and by a better script tomorrow, and read by a person without reading code.

**Known for it.** SQL. Configuration languages with constraints.

**Where we stand.** Good for library types. Skills still describe some checks as prose procedures.

### 6. Explicit unknowns

A check that could not run says so. It is never counted as a pass or a fail.

**Why.** A silent pass adopts something broken. A silent fail discards something sound. Both hide that nobody looked.

**Known for it.** Result types that make the failure case a value the caller must handle.

**Where we stand.** Good. Evidence is resolved or unresolved; a repository check passes, fails or could not run.

### 7. Findability

Someone with a need can find the property that meets it before writing a new one.

**Why.** This is the reason the library exists. A library that cannot be searched gets rewritten.

**Known for it.** Standard libraries with an index by name and by purpose.

**Where we stand.** Weak. One README table lists six properties. Nothing lets a model ask "is there a property for this?" and get an answer.

### 8. Decoupling

A property, its resolver and the skill that uses it can each change without the others changing.

**Why.** Resolvers will be replaced as better tools are borrowed. Skills should not notice.

**Known for it.** Spring's wiring of plain objects through interfaces.

**Where we stand.** Fair. Skills refer to properties by name. The resolver is one file that knows every kind.

### 9. Concise

**What it is.** Each fact is written once, and nothing is written that the framework can work out for itself. The property is `framework.concise`.

**Why we care.** A repeated fact is a place where two copies can disagree. Ceremony hides the point from the reader, and here the reader is a person checking a machine's work.

**Known for it.** Ruby on Rails, whose conventions stand in for configuration; REST, which reuses HTTP's own verbs and addresses.

**Known for lacking it.** Enterprise JavaBeans 2.0, with several interfaces and a deployment descriptor per bean; SOAP web services, with an envelope and a service description around every call.

**In our own framework.** A case file names its property although it sits in that property's directory. That is the first fail to fix.

## Properties we leave aside

| Property | Why it is left aside |
|---|---|
| Performance, concurrency, scale | A run checks tens of instances. A slow check costs seconds |
| Backward compatibility | One maintainer, and every run pins the commit it used. Old instances are migrated by script |
| Comfort of the syntax for a human writer | A model writes instances. A person reads the rendered form |
| Lifecycle, transactions, scoping | Checks hold no state between runs |
| Completeness in advance | A property enters on its second use. Predicting needs produces properties nobody calls |
| Popularity and ecosystem | The library serves this maintainer's projects first |
| Generality across every domain | Families are added for work actually done here |

A property on this list comes back when real use shows it matters, with the case recorded.

## How this document is used

1. **A change to the schema or the library names the consideration it serves.** A change that serves none is not made.
2. **The casebook is filled one property at a time**, starting with composability: subjects that pass, and one that fails for each.
3. **The rubric has one group of questions per property above** and none for the properties left aside.
4. **"Where we stand" is rewritten when it changes**, with the commit that changed it.
