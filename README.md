# Ontology-Driven Analytics

### An architecture for human and AI collaborative analytics

An analytical architecture designed to transform fragmented data, domain knowledge, and business experience into a structured and reusable analytical environment.

The architecture integrates semantic modeling, deterministic computation, multidimensional exploration, AI-assisted analysis, and continuous knowledge feedback.

## Demonstration at a Glance

Total revenue grows while one combination of region, category, and channel quietly loses margin. The included demo finds it without being told where to look. All data is generated for a fictional retail company.

![Total revenue rises while the margin rate of one combination falls](figure.png)

| Check | Result |
|---|---|
| Three planted patterns found | each in 100 of 100 datasets |
| False findings when nothing is planted | 1 of 100 datasets |

Detection depends on the size of the change. The planted decline shown above is 12 points.

| Planted margin decline | Found |
|---|---|
| 12 points | 100 of 100 |
| 6 points | 82 of 100 |
| 4 points | 37 of 100 |
| 3 points | 15 of 100 |

The demo covers only the exploration method, not the full architecture described below. See the [design and pass criteria](DEMO_DESIGN.md) and the [full results and limits](RESULTS.md).

```
pip install -r requirements.txt
python explore.py 1
python explore.py 1 --control
python run_checks.py
```

## Design Philosophy

> Build knowledge from the bottom up.  
> Decompose problems from the top down.  
> Improve through feedback.

The architecture is guided by six principles.

- Data should have explicit definitions.
- Relationships should have verifiable evidence.
- Calculations should follow consistent rules.
- Interpretations should retain their scope and context.
- AI actions should respect defined boundaries.
- Validated experience should become reusable knowledge.

## Architecture Overview

```mermaid
flowchart TD
    A["Source Data"] --> B["Layer 1 Ontology"]
    B --> C["Layer 2 Ontology"]
    C --> D["Deterministic Analytics Engine"]

    D --> E["Visualization"]
    D --> F["Table Mode and MEA"]
    D --> G["Change Decomposition"]

    E --> H["Human and AI Collaboration"]
    F --> H
    G --> H

    H --> I["Verification and Decision Making"]
    I --> J["Knowledge Feedback Loop"]

    J --> B
    J --> C
```

## 1. Layer 1 Ontology — Data Structure

The first ontology layer describes the underlying structure of data.

Its responsibilities include:

- Data source discovery
- Entity and attribute definition
- Primary and composite key identification
- Relationship mapping
- Cardinality and join validation
- Data freshness monitoring
- Evidence and lineage management

The objective is to establish a reliable foundation for both human analysts and AI agents.

## 2. Layer 2 Ontology — Business Semantics

The second ontology layer assigns domain-specific meaning to structured data.

It defines:

- Business entities
- Operational processes
- Measures and dimensions
- Calculation rules
- Aggregation grain
- Attribution rules
- Applicable conditions and exceptions
- Relationships between business domains

Individual analytical applications serve as practical implementations of this semantic layer.

Their accumulated definitions can be reused across analytical functions.

## 3. Deterministic Analytics Engine

The analytics engine converts business definitions into executable calculations.

Key capabilities include:

- Multidimensional aggregation
- Cross-domain analysis
- Validated data relationships
- Consistent metric calculation
- Change and contribution decomposition
- User-defined measures
- Reproducible analytical queries

The engine maintains calculation consistency across visualization, table-based analysis, and AI-assisted workflows.

## 4. Multidimensional Exploratory Analysis — MEA

MEA extends the analytical environment with automated discovery of potentially meaningful patterns.

Conventional analytical workflows often begin with a predefined question or a manually selected set of dimensions.

MEA expands the exploration space by examining combinations of dimensions and identifying candidates for further investigation.

### Bidirectional Exploration

```mermaid
flowchart TD
    A["Analytical Objective"] --> B["Top-down Exploration"]
    A --> C["Bottom-up Exploration"]

    B --> D["Contribution Analysis"]
    C --> E["Local Pattern Discovery"]

    D --> F["Candidate Integration"]
    E --> F

    F --> G["Verification"]
    G --> H["Evidence and Visualization"]
    H --> I["Human or AI Interpretation"]
```

### Top-down Exploration

Starts from aggregate performance and progressively decomposes it into contributing groups.

Primary objectives:

- Identify material contributors to overall change.
- Trace important changes into more detailed dimensions.
- Preserve the relationship between local changes and aggregate performance.

### Bottom-up Exploration

Starts from detailed combinations of dimensions and searches for potentially meaningful deviations.

Primary objectives:

- Discover patterns hidden by aggregate averages.
- Identify emerging risks and opportunities.
- Examine interactions between multiple dimensions.
- Trace local discoveries back to broader business contexts.

### Staged Exploration

MEA uses progressive dimension expansion to manage computational complexity.

- Evaluate simple combinations.
- Retain promising candidates.
- Expand selected candidates by adding dimensions.
- Maintain independent exploration of higher-dimensional combinations.
- Reuse compatible intermediate calculations.
- Disclose incomplete exploration.

Independent exploration helps preserve the possibility of discovering patterns that are invisible at lower dimensions.

### Candidate Evaluation

Candidate assessment considers multiple aspects of analytical relevance.

| Evaluation aspect | Purpose |
|---|---|
| Absolute change | Measure business impact |
| Relative change | Identify significant shifts |
| Contribution | Explain aggregate performance |
| Comparative deviation | Identify unusual behavior |
| Persistence | Separate recurring patterns from temporary changes |
| Sample size | Assess reliability |
| Hierarchical relationships | Reduce redundant exploration |

Candidates are treated as subjects for investigation. Additional verification is required before drawing conclusions.

### Analytical Workflow

1. Define an analytical objective.
2. Explore multidimensional combinations.
3. Identify potential findings.
4. Verify selected candidates.
5. Present supporting evidence.
6. Visualize relevant patterns.
7. Interpret business implications.

## 5. Visualization and Table Mode

The architecture provides complementary analytical interfaces.

| Interface | Purpose |
|---|---|
| Visualization | Visual exploration of distributions and relationships |
| Table Mode | Detailed multidimensional analysis |
| MEA within Table Mode | Automated candidate discovery |
| Change Decomposition | Explanation of aggregate changes |

Discovered candidates can be transferred between analytical interfaces while preserving relevant conditions.

## 6. AI Agent Integration

AI agents operate on top of the governed analytical environment.

They can:

- Understand analytical objectives.
- Select appropriate analytical tools.
- Retrieve relevant domain knowledge.
- Form hypotheses.
- Explore multidimensional relationships.
- Verify discovered candidates.
- Interpret calculated results.
- Present supporting evidence.
- Assist users in navigating analytical interfaces.

Business definitions and deterministic calculation engines provide the analytical foundation.

The architecture is designed to support interchangeable AI models and providers.

## 7. Knowledge Feedback Loop

The system is designed to preserve useful knowledge generated during analytical work.

The feedback process includes:

- Capture newly identified knowledge.
- Record evidence and applicable conditions.
- Identify conflicting definitions and knowledge gaps.
- Validate proposed changes.
- Update relevant knowledge assets.
- Reuse validated knowledge in future tasks.

Knowledge accumulation and selective knowledge delivery are treated as separate responsibilities.

## 8. Human-AI Collaboration

| Component | Responsibility |
|---|---|
| Ontology | Define data and domain semantics |
| Analytics Engine | Calculate consistently |
| MEA | Discover candidate patterns |
| AI Agent | Explore, verify, and interpret |
| Human | Apply judgment and make decisions |
| Knowledge Loop | Preserve validated experience |

The architecture aims to increase analytical leverage while maintaining traceability and human oversight.

## 9. Engineering and Validation Principles

Development emphasizes:

- Reproducible calculations
- Synthetic test datasets
- Hidden-pattern discovery tests
- Control datasets
- False-discovery evaluation
- Regression testing
- Data-grain compatibility
- Exploration coverage reporting
- Runtime and computational efficiency

Exploratory results remain subject to incomplete coverage, statistical uncertainty, and domain-specific limitations.

## 10. Project Status

The architectural concepts have been developed and exercised in a professional analytical environment.

This repository presents a generalized architectural case study.

It contains no proprietary implementation, company data, internal documentation, or production configuration.

### Synthetic demonstration

The exploration method is demonstrated with synthetic data. See [Demonstration at a Glance](#demonstration-at-a-glance).

## Beyond Analytics — Knowledge OS

> Knowledge is accumulated from experience.  
> Intelligence is amplified through structure.  
> Thinking accelerates through feedback.

Knowledge OS is a separate personal research project. It asks whether the principles behind this architecture, bottom-up knowledge, top-down decomposition, and feedback, also help in general knowledge work with AI.

The three lines above are its design thesis, not a result. Early tests found no accuracy benefit from restructuring documents that were already well organized. Whether accumulated knowledge improves later work remains a hypothesis.

The two projects share principles, not code, data, or evidence. The synthetic results in this repository say nothing about the performance of Knowledge OS.

See [KNOWLEDGE_OS.md](KNOWLEDGE_OS.md) for the comparison, the current prototype, and the test results.

## 11. Author's Contribution

My contribution focused on:

- Domain problem definition
- Business process modeling
- Data and semantic architecture
- Analytical engine design
- Multidimensional exploration strategy
- AI integration and workflow design
- Experimental validation
- Product development and integration

The professional implementation benefited from existing organizational infrastructure and AI-assisted development tools.

## Author

**OHCSEOK**

Domain-Driven Analytics · Knowledge Engineering · Applied AI Architecture

---

*Bottom-up knowledge. Top-down reasoning. Continuous feedback.*
