# Reading Profiles and Traces

Verify that the event, unit, time window, workload, build, and process or thread coverage match the reported slowdown.

| Source | What it shows | How to interpret it |
| --- | --- | --- |
| CPU profile | Where computation ran | Network and lock waits are largely invisible. Compare with end-to-end elapsed time. |
| Task trace | Which stage delayed the result | Nested spans overlap. Link parallel stages by dependencies and deferred stages by task ID. |
| Allocations and heap snapshots | Where allocations occur and what retains them | Allocation sites and owners may differ. Compare snapshots from the same phase and account for external buffers. |
| Accelerator trace | Idle time, transfers, and computation | Match host submission to device completion. |

## Stacks

Distinguish a function's self cost from its cumulative cost. For a wrapper with high cumulative cost, inspect its callees. Use separate counters for call frequency because sampled profiles report sample weights.

Check how many application frames are resolved. Match native symbols to the build and source maps to generated code. Check function names for interpreted or JIT-compiled code. Report usable coverage and count each sample once in cost breakdowns, including unresolved samples.

In pprof, use `-top` for flat cost, `-top -cum` for cumulative cost, and `-peek` for callers and callees. Select the relevant sample type with `-sample_index`.

## Comparing recordings

Match event types and sampling rules. Account for window length, machines, versions, workload, and coverage. Normalize costs per unit of time and per completed task when denominators are available. Falling traffic can increase a background thread's share of samples at a steady 0.2 CPU cores. Check wakeups and idle polls before changing its timer.
