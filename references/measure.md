# Comparable Measurements

| Scenario | Measurement boundary |
| --- | --- |
| Command, file, or stream | Time from invocation to a usable result, including saving if the user waits for it. For streams, measure time to first item and to completion separately. |
| Function or long-running process | Time inside the process. Consume the computed result, wait for deferred work, and separate first-call from steady-state measurements. |
| Service, queue, or UI | Time from request arrival to a result at the consumer. Count accepted, completed, rejected, and overdue operations separately. |
| Memory, energy, or cost | Define the accounting boundary, such as the process tree or the whole device. Relate peak memory or full-cycle consumption to work completed. |

## Before repeating an operation

Check the command and its inputs before the first run. A timer may repeat writes, consume a queue, send notifications or incur charges. Use a disposable fixture with the same starting state for each trial, including warmups. If resetting data changes the workload or takes time, define whether it belongs inside the measurement. Check that the same number of valid results reached the consumer.

## Comparison conditions

- Record the version, build, inputs, concurrency, and environment limits. Reset mutable data before each run. For scaling tests, use several sizes, including a large input, and a representative distribution.
- Separate cold and warm runs. A fresh process can still read from a warm OS file cache. Include build and setup when they are part of the operation. Alternate variants if load drifts. Measure speed with detailed profiling turned off as well.
- Report median and range for elapsed time. For tail latency, collect per-operation timings and report sample size and timeouts. Compute cross-machine percentiles from pooled observations or compatible histograms. For hard deadlines, report the worst observed time and missed deadlines.
- Under load, change one parameter at a time and reproduce the arrival pattern. Waiting for each response before sending the next request can hide queue growth. Compare arrival rate, successful completions, latency, and errors.
- Use the baseline for percentage changes and say which value increased or decreased. Use absolute change when the baseline is zero. For cost, distinguish resource savings from rate changes.

## Decide what the comparison supports

- Pick a practical threshold in the user's units before comparing. Compare an unchanged build against itself when the expected gain is small or load varies. Repeat independently if needed. A range describes the observed spread. It gives no confidence level.
- Balance A then B and B then A on matched inputs. Keep raw pairs. Compare the difference in medians with the median of within-pair differences. If signs disagree or the second run usually wins, compare A and B in the same position, then reset shared state and retest.
- Report attempts, successes and incomplete pairs by order. A timeout gives a cutoff with no valid result. Excluding it can favor one variant. Batch times cannot establish per-request p99.
- Going from 100 ms to 80 ms saves 20% of elapsed time. For identical sequential work this permits 25% more completions per unit time. For a service, count unique correct results visible by the deadline, outstanding work and time to drain.

## Command timer

From the project directory, use [measure.py](../scripts/measure.py) with Python 3.7 or later. Pass one command or two separated by `:::`.

```sh
python3 /path/to/skill/scripts/measure.py --runs 6 -- ./before input.csv ::: ./after input.csv
```

Pass `--warmup 1` before `--` for one warmup per variant. Each command inherits the current directory and environment. With two commands, choose an even run count to balance both orders. The timer alternates order and stops on the first failure.

The timer discards command stdout. Verify results separately. If consuming the output affects performance, keep the normal output path and use a project or OS timer.

Each invocation starts a new process. Startup and scheduling can dominate short commands. Warmups can prime shared caches. Measure steady state inside the application.

Use `--timeout 30` to limit each invocation to 30 seconds. On POSIX a timeout stops the command's process group. Elsewhere only the direct process is stopped. Detached work may survive. Use external isolation for side effects. Keep credentials out of arguments and logs. Child stderr is inherited.

Add `--json` for raw rounds, summaries, comparisons and warnings. A and B follow command-line order. Deltas are B minus A in ms. The percentage uses A’s median as the baseline. Pair counts show how often each command finished faster, without inferring significance. Failures return a nonzero status and partial data with no comparison.

## Peak memory

On Linux, GNU Time reports peak RSS in KiB with `%M`. Do not treat it as the simultaneous total for a process tree. For a service use the appropriate workload boundary and record memory limits.

```sh
/usr/bin/time -f '%M' ./program input.csv
```
