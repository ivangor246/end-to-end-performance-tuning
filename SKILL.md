---
name: end-to-end-performance-tuning
description: >-
  Diagnose slow software, review profiles and performance regressions, or
  optimize latency, throughput, memory and cost in code, queries, UI, services,
  startup and builds. Use for both measured fixes and analysis without execution.
license: MIT OR Apache-2.0
---

# End-to-End Performance Tuning

## Choose the task

- Start with the available evidence. Respect limits on execution, measurements and edits. Ask only if a missing decision changes the goal or what is safe.
- For a **review**, analyze without editing. If you cannot run code, give the strongest supported finding, what is uncertain and one check that would resolve it.
- For **diagnosis**, trace the operation and rank causes. For **optimization**, also test a change if justified. New load, charges, migrations and external writes need authorization.
- Inspect commands, inputs, destinations and side effects before the first run. Isolate mutable state for every trial, including warmups. Continue safe analysis if you cannot contain side effects.

## Find what limits the result

1. Define when the consumer has a usable result, the primary metric, target and acceptable trade-offs. Count equivalent, correct work. If the goal is already met, stop unless another objective remains.
2. Follow the path from input to usable result. Separate waiting from computation, identify the critical path and inspect work still queued at completion. For regressions compare the last good and first bad states.
3. Use the [profile guide](references/profiles.md) for recordings and check the relevant [patterns](references/patterns.md) for pitfalls before choosing a fix. Rank by end-to-end benefit, evidence and cost.
4. For the leading hypothesis, name a signal that could disprove it. Try the cheapest decisive check. Bound potential gain before investing in a fix.

## Test a change

- Capture a representative baseline **before editing** using the [measurement guide](references/measure.md). If an authorized edit must proceed without measurements, identify the missing comparison.
- Make one small change. Identify an assumption it introduces and test a case that could break it. Compare with the original through the public entry point, including values, order, freshness, failures and side effects.
- Repeat the full operation on matched inputs. Vary size or distribution where the trade-off might reverse. Compare each scenario against noise and the target. Check memory, queues, setup and deferred work.
- Keep only justified changes. Discard failed experiments in their own workspace or undo only your identifiable edits. Preserve concurrent work. Stop at the target, budget limit or when no credible next step remains.

## Report

Lead with the decision and where it applies. Separate observations, estimates and unknowns. For each measured scenario give inputs, conditions, before/after values with units, sample counts, spread and failures. Include checks, trade-offs, regressions and inconclusive results. Give a reproducible next step for any decisive gap. Omit sensitive data.
