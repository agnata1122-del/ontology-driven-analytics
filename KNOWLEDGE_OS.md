# Knowledge OS

### Applying the same design principles beyond analytics

> Knowledge is accumulated from experience.  
> Intelligence is amplified through structure.  
> Thinking accelerates through feedback.

This is the design thesis of the project, not a summary of its results. The second and third lines are still being tested, and the first experiments did not confirm the second. See [What has been tested](#what-has-been-tested).

**Status: personal research prototype.** Knowledge OS (KOS) is a local-first environment for keeping the knowledge that forms while a person works with AI: what was decided, why, and what later changed. Its source code is not public.

## Relationship to Ontology-Driven Analytics

Both projects follow three principles.

| Principle | Meaning |
|---|---|
| Build knowledge from the bottom up | Find meaning and relationships in real cases before generalizing |
| Decompose problems from the top down | Start from a purpose and divide it into questions that can be answered |
| Improve through feedback | Check outcomes and carry verified lessons into the next task |

[Ontology-Driven Analytics](README.md) applies them to data analysis. KOS asks whether they also help in general knowledge work. The two projects share principles, not code, data, or results.

```mermaid
flowchart TD
    P["Shared principles<br/>Bottom-up · Top-down · Feedback"]

    P --> ODA
    P --> KOS

    subgraph ODA["Ontology-Driven Analytics"]
        direction TB
        A1["Source data"] --> A2["Layer 1: data structure"]
        A2 --> A3["Layer 2: business semantics"]
        A3 --> A4["Deterministic engine and MEA"]
        A4 --> A5["Verification and decision"]
        A5 -.-> A3
    end

    subgraph KOS["Knowledge OS"]
        direction TB
        B1["Original documents and conversations"] --> B2["Search over original text"]
        B1 --> B3["Structure, where work needs it"]
        B3 --> B4["Meaning confirmed by the user"]
        B2 --> B5["Work with a chosen AI assistant"]
        B4 --> B5
        B5 -.-> B4
    end
```

Dashed lines are feedback paths. They describe the design. Neither project has yet shown that its feedback path improves later work.

### Where the two correspond

| Ontology-Driven Analytics | Knowledge OS | Match |
|---|---|---|
| Layer 1: data structure | Rule-based discovery of keys and links between tables, confirmed by the user | Close, at a much smaller scale |
| Layer 2: business semantics | Definitions, rules, and criteria confirmed by the user | Close in concept |
| Deterministic engine | Counts, sums, averages, and ratios computed by code from a stored definition | Partial. It calculates, but does not execute work processes |
| Visualization | Pages built from user-approved definitions | Partial. Metric pages only |
| AI agent | An assistant chosen by the user, connected through plain files and written instructions | Close in concept. Tested with one vendor so far |
| Knowledge feedback loop | Recorded decisions, reasons, and replacements | Shared goal. Benefit unproven |
| MEA | None | **No counterpart.** MEA tests statistical patterns. KOS search only retrieves text that was already written |

The analytics demo in this repository implements the exploration method only. The other rows compare that project's described architecture with the KOS prototype, not two public code bases.

## Design

### Two ontology layers

| Layer | Question | Examples |
|---|---|---|
| Layer 1, structure | Where does this come from, and how does it connect? | Sources, keys, row meaning, links between tables |
| Layer 2, meaning | What does it mean for this work? | Definitions, metrics, criteria, exceptions |

Layer 1 can largely be checked against the data. Layer 2 cannot, because it depends on purpose, so a person confirms it. An AI may propose a definition but does not approve it.

### Vibe Canvas

Vibe Canvas is the step in which a person and an AI define the meaning of work while building something usable. The definition is not required to exist beforehand.

1. The user asks for a page, such as an overview of weak areas.
2. If a deciding term is undefined, the system asks about that one term first.
3. The answer is stored as knowledge, separately from the page.
4. The AI writes a definition. Code performs the calculation.
5. The user reviews and approves the result.

The prototype supports a minimal version, limited to metric pages. General software generation is a design goal, not a feature.

### Knowledge that does not depend on one AI

Knowledge is stored as readable Markdown and JSON files in a folder the user controls. An assistant with access to that folder can read it without a proprietary format. Portability of the format does not prove equal performance across models. So far only Claude models have been tested.

### Accumulation is separate from context

Storing more should not mean sending more to the AI on every question. KOS keeps the full record and retrieves a small part for each task. In one test, adding lexical search over the original text cut the cost per answer by about 37 percent. That gain came from search, not from restructuring the knowledge. In the current prototype, built-in search covers only the recorded knowledge. Original documents are searched by the assistant itself.

### Structure only where work needs it

An earlier version assumed that all material should be converted into structured knowledge. The experiments below did not support that, so the principle changed.

- Keep well-organized sources as they are.
- Structure material only when its lack of structure causes a problem.
- Define meaning together when it is unclear.
- Turn repeated judgment into a method, and repeated calculation into a tool.

### Acceleration of Thinking

The long-term design goal is that solved problems become starting points, so that attention can move to new ones. It would be supported if repeated work needed less effort or produced better results than the same AI working from ordinary records. This has not been shown.

## What has been tested

All tests used records from the author's personal projects or public datasets. The personal records are private, so these results cannot be reproduced from this repository. Read them as a development log, not as a benchmark.

| Test | Result | Reading |
|---|---|---|
| Finding facts in project records, 36 questions | Original text 36, plain notes 34, structured knowledge 35 | No accuracy benefit. Structured knowledge cost about three times as much per answer |
| The same kind of test on harder records, 36 questions | Original text 32, original text with search 33, structured knowledge 32 | No accuracy benefit |
| Combining facts across documents, 12 questions asked 3 times | Original text with search: 36 of 36 | No room left for structure to help, so a planned measurement table was not built |
| Adding a short list of changed decisions, 8 questions asked 3 times | 18 correct without the list, 24 with it, 15 when the relevant line was missing | Exploratory. The questions had been used before, and an incomplete list may do harm |
| Rule-based discovery of structure in 3 public databases | Rules found 62 of 63 items, a general AI found 63 | Did not beat the general AI. The data was too clean to separate them |
| Revising text with accumulated feedback notes, blind comparison | Notes preferred 11 times, no notes 8 times. 14 were required | Not confirmed |

Limits that apply throughout:

- The samples are small, with one user and one AI vendor.
- Questions, answers, and grading were mostly produced by models from that vendor.
- The records were already well organized. Scattered or informal records were not tested.

## What is and is not established

| Statement | Status |
|---|---|
| Well-organized original documents can be used directly | Supported in these tests |
| Search can reduce the cost of using long records | Observed in one test |
| Restructuring good documents improves answers | Not supported in these tests |
| Recording changed decisions prevents outdated answers | Early signal only |
| Recording tacit knowledge and reasons for decisions reduces repeated explanation | Not tested |
| Tracking repeated mistakes reduces them | Not tested |
| Performance improves as knowledge accumulates | Hypothesis |
| Knowledge from one field helps in another | Hypothesis |

The synthetic MEA results in this repository concern statistical pattern detection. They are not evidence about KOS.

## Current direction

Question-answering tests on well-organized documents have stopped. The next question is:

> When a task is repeated, does accumulated knowledge lead to better results with less effort than the same AI using the raw record of earlier work?

A small trial on one repeated judgment task is in preparation. Its criteria were fixed before the first judgment. A negative result will be reported as such.

## Scope

This document describes general design principles and independent personal work. It contains no employer code, data, internal systems, business rules, or operational figures.

---

Concept & Architecture by OHCSEOK · 2026
