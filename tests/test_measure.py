"""Deterministic arithmetic and CLI checks. No machine speed thresholds."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import measure


class MeasurementTests(unittest.TestCase):
    def simulate(self, argv, samples):
        args, cmds = measure.arguments(argv.split())
        with patch.object(measure, "measure", side_effect=samples) as call:
            result = measure.benchmark(args, cmds)
        return result, [c[0][0][0] for c in call.call_args_list]

    def test_warmups_and_order(self):
        r, commands = self.simulate("--warmup 1 --runs 3 -- x ::: y",
                                    [999, 998, 20, 10, 11, 19, 21, 12])
        self.assertEqual(commands, list("yxxyyxxy"))
        self.assertEqual(r["summary"]["A"], dict(n=3, median_ms=20, min_ms=19, max_ms=21))
        self.assertEqual(r["comparison"]["change_pct"], -45)
        self.assertEqual(r["comparison"]["paired_delta_ms"], -9)
        self.assertEqual(r["comparison"]["faster_in_pairs"], {"A": 0, "B": 3, "ties": 0})
        self.assertIn("Unequal", " ".join(r["warnings"]))

    def test_balanced_pairs_and_ties(self):
        r, _ = self.simulate("--runs 4 -- x ::: y", [11, 9, 8, 10, 7, 7, 10, 8])
        self.assertEqual(r["comparison"]["faster_in_pairs"], {"A": 1, "B": 2, "ties": 1})
        self.assertFalse(r["warnings"])

    def test_shared_cache(self):
        r, _ = self.simulate("-- x ::: y", [100, 10] * 6)
        c = r["comparison"]
        self.assertEqual(c["change_pct"], 0)
        self.assertEqual(c["paired_by_order_ms"], {"AB": -90, "BA": 90})
        self.assertIn("order", " ".join(r["warnings"]))

    def test_two_different_estimands(self):
        r, _ = self.simulate("-- x ::: y", [100, 102, 102, 100, 100, 102, 122, 120,
                                             120, 104, 104, 120])
        self.assertEqual(r["comparison"]["delta_ms"], -7)
        self.assertEqual(r["comparison"]["paired_delta_ms"], 2)
        self.assertIn("disagree", " ".join(r["warnings"]))

    def test_zero_and_single(self):
        r, _ = self.simulate("--runs 1 -- x ::: y", [0, 4])
        self.assertIsNone(r["comparison"]["change_pct"])
        self.assertEqual(r["comparison"]["delta_ms"], 4)
        self.assertIn("unknown", " ".join(r["warnings"]))
        r, _ = self.simulate("--runs 2 -- x", [4, 6])
        self.assertIsNone(r["comparison"])
        self.assertEqual(r["summary"]["A"]["median_ms"], 5)

    def test_invalid_args(self):
        for line in ("", "::: b", "a :::", "a ::: b ::: c", "--runs 0 x",
                     "--warmup -1 x", "--timeout nan x", "--timeout 0 x",
                     "--timeout inf x", "--timeout 1e100 x"):
            with self.subTest(line=line), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as ex:
                    measure.arguments(line.split())
                self.assertEqual(ex.exception.code, 2)

    def test_failure_retains_the_partial_round(self):
        fail = subprocess.CalledProcessError(6, ["sensitive-argument"])
        r, calls = self.simulate("-- x ::: y", [5, 6, 8, fail])
        self.assertEqual(calls, list("xyyx"))
        self.assertEqual(r["rounds"][-1]["ms"], {"B": 8})
        self.assertNotIn("sensitive-argument", json.dumps(r))
        self.assertIn("exit status 6", r["error"])
        self.assertIsNone(r["comparison"])
        r, _ = self.simulate("--warmup 1 -- x", [fail])
        self.assertIn("warmup", r["error"])
        self.assertEqual(r["rounds"], [])

    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/measure.py"), *args],
                              capture_output=True, text=True, timeout=15)

    def test_json_success(self):
        result = self.cli("--runs", "2", "--json", "--", sys.executable,
                          "-c", "print('private')", ":::", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("private", result.stdout + result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["rounds"]), 2)

    def test_timeout_preserves_elapsed_precision(self):
        # Exercise the blocking wait path without relying on scheduler speed.
        with patch.object(measure.subprocess, "Popen") as start:
            proc = start.return_value
            proc.returncode = 0
            elapsed = measure.measure(["noop"], 5)
            proc.wait.assert_called_once_with()
            self.assertGreaterEqual(elapsed, 0)

    @unittest.skipUnless(os.name == "posix", "POSIX process groups")
    def test_timeout_cleans_up_group(self):
        failure = subprocess.TimeoutExpired(["noop"], 1)
        with patch.object(measure.subprocess, "Popen") as start, \
             patch.object(measure, "wait_for_exit", side_effect=failure), \
             patch.object(measure.os, "killpg") as kill:
            with self.assertRaises(subprocess.TimeoutExpired):
                measure.measure(["noop"], 1)
            self.assertTrue(start.call_args[1]["start_new_session"])
            kill.assert_called_once_with(start.return_value.pid, measure.signal.SIGKILL)
            start.return_value.wait.assert_called_once_with()

    def test_errors_and_timeout(self):
        for command in [[sys.executable, "-c", "raise SystemExit(4)", "private"],
                        ["missing-program-private-991"]]:
            for args in [[], ["--json"]]:
                result = self.cli(*args, "--", *command)
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("private", result.stderr + result.stdout)
                if args:
                    self.assertTrue(json.loads(result.stdout)["error"])
        result = self.cli("--timeout", "0.1", "--json", "--", sys.executable,
                          "-c", "import time; time.sleep(20)")
        self.assertEqual(result.returncode, 1)
        self.assertIn("timeout", json.loads(result.stdout)["error"])
