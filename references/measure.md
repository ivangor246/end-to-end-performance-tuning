# Comparable Measurements

| Scenario | Measurement boundary |
| --- | --- |
| Command, file, or stream | Time from invocation to a usable result, including saving if the user waits for it. For streams, measure time to first item and to completion separately. |
| Function or long-running process | Time inside the process. Consume the computed result, wait for deferred work, and separate first-call from steady-state measurements. |
| Service, queue, or UI | Time from request arrival to a result at the consumer. Count accepted, completed, rejected, and overdue operations separately. |
| Memory, energy, or cost | Define the accounting boundary, such as the process tree or the whole device. Relate peak memory or full-cycle consumption to work completed. |

## Comparison conditions

- Record the version, build, inputs, concurrency, and environment limits. Reset mutable data before each run. For scaling tests, use several sizes, including a large input, and a representative distribution.
- Separate cold and warm runs. A fresh process can still read from a warm OS file cache. Include build and setup when they are part of the operation. Alternate variants if load drifts. Measure speed with detailed profiling turned off as well.
- Report median and range for elapsed time. For tail latency, collect per-operation timings and report sample size and timeouts. Compute cross-machine percentiles from pooled observations or compatible histograms. For hard deadlines, report the worst observed time and missed deadlines.
- Under load, change one parameter at a time and reproduce the arrival pattern. Waiting for each response before sending the next request can hide queue growth. Compare arrival rate, successful completions, latency, and errors.
- Use the baseline for percentage changes and say which value increased or decreased. Use absolute change when the baseline is zero. For cost, distinguish resource savings from rate changes.

## Command timer

From the project directory, use [measure.py](../scripts/measure.py) with Python 3.7 or later. Pass one command or two separated by `:::`.

```sh
python3 /path/to/skill/scripts/measure.py --runs 6 -- ./before input.csv ::: ./after input.csv
```

Pass `--warmup 1` before `--` for one warmup per variant. The timer runs each command in a separate process with the current directory and environment, alternates variant order, reports elapsed times and medians, and stops on command failure.

The timer discards command stdout. Verify results separately. If consuming the output affects performance, keep the normal output path and use a project or OS timer.

## Peak memory

On Linux, GNU Time reports peak RSS in KiB with `%M`.

```sh
/usr/bin/time -f '%M' ./program input.csv
```
