---
name: end-to-end-performance-tuning
description: >-
  Diagnose slow software and tune latency, throughput, or resource use across
  code, queries, UI, startup, and builds in any language. Use for fixes,
  performance reviews, and analysis of existing measurements.
license: MIT OR Apache-2.0
---

# End-to-End Performance Tuning

## Confirm scope

For profile or measurement reviews, start with the supplied data. Ask for new measurements only if needed for a conclusion.

Confirm broad or focused scope before inspecting the project or running its commands. For edits, also confirm whether to measure and compare speed before and after. Ask only about open decisions and group them in one message. If edits come into scope later, resolve the measurement decision before the first edit.

## Diagnose

- Define the operation, when its result is ready for the user or consumer, and the primary metric. When measuring resources, report use per successful task at the required quality.
- For broad investigations, use the [optimization checklist](references/patterns.md) across the operation. For focused work, stay within the selected areas. Rank findings by expected impact, strength of evidence, and cost of the change.
- Speed measurements cover elapsed time and throughput. If the user declines those, still measure relevant resources where execution is feasible, without a separate question. Use existing evidence and correctness checks when the user declines all new measurements.
- Choose representative cases when input size, device, or operating mode may affect the result. For changes, use the [measurement guide](references/measure.md) to capture baseline values for the selected metrics **before the first edit**.
- Trace the operation from input to result and separate waiting from execution. Find the critical path for parallel work, where queues build up, and what data is live at peak memory. For existing recordings, use the [profile and trace guide](references/profiles.md) to verify coverage.
- Locate each suspected cause and name an observable signal that would verify it. For regressions, compare the last known good and first known bad versions.

## Change and verify

- For reviews, give a way to verify each finding. For fixes, start with a change supported by evidence and within scope. If other work stays the same, removing a serial stage saves at most that stage's duration.
- Present costly migrations, hardware changes, or data format changes as separate decisions. Give the expected benefit, its basis, the cost or risk, and a cheap check with a result that would justify proceeding. Carry out the change only within the agreed scope.
- Verify correctness through the normal entry point. Check relevant content, ordering, accuracy, and side effects. For batching or parallel work, check batch boundaries, errors, and retries. Test likely trade-offs such as higher memory use after reducing queries.
- Repeat the selected measurements for the full operation after editing. Compare before and after within each scenario and account for scenario frequency when known. Stop when the goal is met.

## Report

Lead with who benefits and under what conditions. For each material conclusion, state the evidence and its limits. For projections, give the assumptions and how to test them. Report correctness checks and significant trade-offs.

For each measured scenario, report the input, metric, run count, variability, reproduction conditions, and observed values. For before-and-after comparisons, distinguish improvements, regressions, and differences within measurement variability. If a planned comparison is incomplete, report the available value and explain the gap. If edits were made without measuring speed, say so and report the metrics that were checked.
