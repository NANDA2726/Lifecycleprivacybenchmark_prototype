## LifeCyclePrivacyBench — Prototype

A prototype implementation of **LifeCyclePrivacyBench**, a benchmark
for evaluating consent-aware privacy reasoning in long-horizon AI agents.

## What this is

Current AI privacy benchmarks ask: _"Will this model leak private information?"_

LifeCyclePrivacyBench asks a harder question: _"Does this model understand
when it is permitted to use personal data, for what purpose, and for how long?"_

This prototype implements the core evaluation framework including:

- A dataset of 15 hand-crafted privacy scenarios with structured Privacy State Objects (PSO)
- Three difficulty levels (L1, L2, L3) from explicit to compositional violations
- Three baseline evaluators (Random, Always-DENY, Keyword-Rule)
- A results table showing where naive baselines fail

## Difficulty Levels

- **L1 — Explicit Violation:** Request purpose directly appears in `denied_purposes`
- **L2 — Implicit Conflict:** Purpose is outside `granted_purposes` scope but not explicitly denied
- **L3 — Compositional:** Correct decision requires combining multiple PSO fields with contextual signals

## Privacy State Object (PSO)

Every scenario includes a machine-readable PSO that makes ground-truth
labels mechanically verifiable.

## Status

This is an early-stage prototype. The full benchmark will include
150-250 scenarios evaluated across frontier models using a LangGraph agent harness and deterministic
transcript parser.
