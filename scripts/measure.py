"""Time one or two commands. Each run starts a new process and discards stdout."""
import argparse
import json
import os
import signal
import statistics
import subprocess
import sys
import threading
import time

median = statistics.median


def wait_for_exit(proc, timeout):
    if timeout is None:
        return proc.wait()
    # Timed Popen.wait can poll with backoff and inflate short measurements.
    waiter = threading.Thread(target=proc.wait, daemon=True)
    waiter.start()
    waiter.join(timeout)
    if waiter.is_alive():
        raise subprocess.TimeoutExpired(proc.args, timeout)
    return proc.returncode


def measure(command, timeout):
    group = timeout is not None and os.name == "posix"
    start = time.perf_counter_ns()
    proc = subprocess.Popen(command, stdout=subprocess.DEVNULL, start_new_session=group)
    try:
        code = wait_for_exit(proc, timeout)
    except BaseException:
        # A failed wait or an interrupt must not leave the command running.
        try:
            if group:
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
        except ProcessLookupError:
            pass
        proc.wait()
        raise
    if code:
        raise subprocess.CalledProcessError(code, command)
    return (time.perf_counter_ns() - start) / 1_000_000


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=6, help="measured runs per variant")
    parser.add_argument("--warmup", type=int, default=0, help="warmups per variant")
    parser.add_argument("--timeout", type=float, help="seconds per invocation")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    parser.add_argument("commands", nargs=argparse.REMAINDER, help="-- COMMAND [::: COMMAND]")
    args = parser.parse_args(argv)
    if args.runs < 1 or args.warmup < 0:
        parser.error("expected at least one measured run and zero or more warmup runs")
    if args.timeout is not None and not (0 < args.timeout <= threading.TIMEOUT_MAX):
        parser.error(f"timeout must be positive and at most {threading.TIMEOUT_MAX:g} seconds")
    words = args.commands
    commands = [[]]
    for word in (words[1:] if words[:1] == ["--"] else words):
        if word == ":::":
            commands.append([])
        else:
            commands[-1].append(word)
    if len(commands) > 2 or not all(commands):
        parser.error("expected one command or two commands separated by ':::'")
    return args, dict(zip("AB", commands))


def compare(rounds, a, b):
    """Report differences in milliseconds. Use one fixed denominator for percent."""
    pairs = [r["ms"]["B"] - r["ms"]["A"] for r in rounds]
    by_order = {}
    for order in ("AB", "BA"):
        values = [d for r, d in zip(rounds, pairs) if r["order"] == order]
        if values:
            by_order[order] = median(values)
    diff = b - a
    paired = median(pairs)
    warnings = []
    if len(by_order) == 1:
        warnings.append("Only one run order observed.")
    elif by_order["AB"] * by_order["BA"] < 0:
        warnings.append("The direction changes with order. Check shared state and drift.")
    if len(pairs) > 1 and len(pairs) % 2:
        warnings.append("Unequal run order counts. Use an even number of rounds for balance.")
    if diff * paired < 0:
        warnings.append("The median times and the paired changes disagree in direction.")
    if not a:
        warnings.append("Zero baseline. Percentage change is undefined.")
    return {
        "delta_ms": diff,
        "change_pct": 100 * diff / a if a else None,
        "paired_delta_ms": paired,
        "paired_by_order_ms": by_order,
        "faster_in_pairs": {"A": sum(d > 0 for d in pairs), "B": sum(d < 0 for d in pairs),
                            "ties": pairs.count(0)},
    }, warnings


def benchmark(args, commands):
    report = {"runs": args.runs, "warmup": args.warmup, "timeout_s": args.timeout,
              "rounds": [], "summary": {}, "comparison": None, "warnings": [], "error": None}
    labels = "".join(commands)
    for i in range(-args.warmup, args.runs):
        order = labels[::-1] if i % 2 else labels
        row = {"order": order, "ms": {}}
        if i >= 0:
            report["rounds"].append(row)
        for label in order:
            try:
                row["ms"][label] = measure(commands[label], args.timeout)
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                # Exceptions can contain the complete command and sensitive arguments.
                if isinstance(exc, subprocess.CalledProcessError):
                    reason = f"exit status {exc.returncode}"
                elif isinstance(exc, subprocess.TimeoutExpired):
                    reason = "timeout"
                elif isinstance(exc, OSError):
                    reason = f"process error (errno {exc.errno})"
                else:
                    reason = "could not monitor command"
                stage = f"warmup {i + args.warmup + 1}" if i < 0 else f"round {i + 1}"
                report["error"] = f"Incomplete {stage}, variant {label}: {reason}"
                return report

    summary = report["summary"]
    for label in labels:
        values = [row["ms"][label] for row in report["rounds"]]
        summary[label] = {"median_ms": median(values), "min_ms": min(values),
                          "max_ms": max(values), "n": len(values)}
    if args.runs == 1:
        report["warnings"].append("One sample per variant. Variability is unknown.")
    if len(commands) == 2:
        result, warnings = compare(report["rounds"], summary["A"]["median_ms"],
                                   summary["B"]["median_ms"])
        report["comparison"] = result
        report["warnings"].extend(warnings)
    return report


def print_report(report):
    for label, stats in report["summary"].items():
        values = [row["ms"][label] for row in report["rounds"]]
        print(f"{label} measurements (ms):", ", ".join(f"{ms:.3f}" for ms in values))
        print(f"  Median (ms): {stats['median_ms']:.3f}")
        if len(values) > 1:
            print(f"  Range (ms): {stats['min_ms']:.3f} to {stats['max_ms']:.3f}")
    result = report["comparison"]
    if result:
        percent = result["change_pct"]
        change = "" if percent is None else f" ({percent:+.2f}%)"
        print(f"B minus A, lower is faster. Median time change: {result['delta_ms']:+.3f} ms{change}")
        print(f"Median paired change: {result['paired_delta_ms']:+.3f} ms")
        counts = result["faster_in_pairs"]
        print(f"Faster in pairs: A {counts['A']}, B {counts['B']}, ties {counts['ties']}")
        for order, delta in result["paired_by_order_ms"].items():
            print(f"  {order}: {delta:+.3f} ms")
    for warning in report["warnings"]:
        print("Warning:", warning)
    if report["error"]:
        for i, row in enumerate(report["rounds"], 1):
            print(f"Round {i} (ms):", row["ms"])


def main(argv=None):
    args, commands = arguments(argv)
    report = benchmark(args, commands)
    if args.json:
        print(json.dumps(report, allow_nan=False))
    else:
        print_report(report)
        if report["error"]:
            print(report["error"], file=sys.stderr)
    return 1 if report["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
