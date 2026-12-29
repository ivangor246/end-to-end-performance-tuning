# Reading Profiles and Traces

Verify that the event, unit, time window, workload, build, and process or thread coverage match the reported slowdown.

| Source | What it shows | How to interpret it |
| --- | --- | --- |
| CPU profile | Where computation ran | Network and lock waits are largely invisible. Compare with end-to-end elapsed time. |
| Task trace | Which stage delayed the result | Nested spans overlap. Link parallel stages by dependency and deferred stages by task ID. Recompute the critical path after each proposed change. Check whether earlier enqueueing advances pickup. |
| Allocations and heap snapshots | Where allocations occur and what retains them | Allocation sites and owners may differ. Compare snapshots from the same phase and account for external buffers. |
| Accelerator trace | Idle time, transfers, and computation | Match host submission to device completion. |

## Stacks

Distinguish a function's self cost from its cumulative cost. For a wrapper with high cumulative cost, inspect its callees. Use separate counters for call frequency because sampled profiles report sample weights.

Check how many application frames are resolved. Match native symbols to the build and source maps to generated code. Check function names for interpreted or JIT-compiled code. Report usable coverage and count each sample once in cost breakdowns, including unresolved samples.

In pprof, use `-top` for flat cost, `-top -cum` for cumulative cost, and `-peek` for callers and callees. Select the relevant sample type with `-sample_index`.

## Comparing recordings

Match event types and sampling rules. Account for window length, machines, versions, workload, and coverage. Normalize costs per unit of time and per completed task when denominators are available. Falling traffic can increase a background thread's share of samples at a steady 0.2 CPU cores. Check wakeups and idle polls before changing its timer.

## When evidence is incomplete

A larger share can hide an absolute reduction. For 100 equivalent tasks, a function using 20% of 10 CPU seconds costs 20 ms per task. At 40% of 4 CPU seconds it costs 16 ms. This alone says nothing about wall time. If shares cover only resolved samples, multiply by resolved weight. Bound the total by assigning none and then all of the unknown weight to the function. If the decision changes, resolve symbols before recommending a reversal.

For an offline review, identify what the recording covers, state the strongest supported conclusion, and name the one missing observation most likely to change the decision. For example, a CPU profile cannot resolve a suspected network stall. A trace linking request arrival to the last response byte can distinguish waiting from local work.
