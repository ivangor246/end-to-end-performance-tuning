"""Measure wall-clock time for one or two commands using a monotonic clock."""

import argparse
import shlex
import statistics
import subprocess
import time


def measure(command):
    start = time.perf_counter_ns()
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
    return (time.perf_counter_ns() - start) / 1_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=6, help="measured runs per variant")
    parser.add_argument("--warmup", type=int, default=0, help="warmup runs per variant")
    parser.add_argument("commands", nargs=argparse.REMAINDER, help="-- COMMAND [::: COMMAND]")
    args = parser.parse_args()
    if args.runs < 1 or args.warmup < 0:
        parser.error("expected at least one measured run and zero or more warmup runs")

    commands = [[]]
    words = args.commands
    if words[:1] == ["--"]:
        words = words[1:]
    for word in words:
        if word == ":::":
            commands.append([])
        else:
            commands[-1].append(word)
    if len(commands) > 2 or not all(commands):
        parser.error("expected one command or two commands separated by ':::'")

    samples = [[] for _ in commands]
    for trial in range(-args.warmup, args.runs):
        order = range(len(commands))
        if trial % 2:
            order = reversed(order)
        for index in order:
            command = commands[index]
            try:
                elapsed = measure(command)
            except (OSError, subprocess.CalledProcessError) as error:
                parser.exit(1, f"Failed to run {command[0]} ({error})\n")
            if trial >= 0:
                samples[index].append(elapsed)

    for command, durations in zip(commands, samples):
        print(" ".join(map(shlex.quote, command)))
        print("  Measurements (ms):", ", ".join(f"{ms:.3f}" for ms in durations))
        print(f"  Median (ms): {statistics.median(durations):.3f}")


if __name__ == "__main__":
    main()
