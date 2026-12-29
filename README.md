# End-to-End Performance Tuning

Find what delays a result, test a small fix and check whether it helps users. Use this [Agent Skill](https://agentskills.io/specification) with code, service traces, query plans, builds or saved measurements. It can review evidence without changing the project.

## Install

1. Download the file ending in `-skill.zip` from the [latest release](https://github.com/ivangor246/end-to-end-performance-tuning/releases/latest).
2. Import the ZIP in a client that supports skill uploads. For a folder-based setup, extract the archive into your skills directory. Keep `end-to-end-performance-tuning/SKILL.md` together with its supporting folders.
3. Select `end-to-end-performance-tuning` in your project and describe what feels slow, any constraints and how you will judge success.

## Try it

- “Review this CPU profile and request trace. What explains the long wait? Do not run code or edit files.”
- “Reduce peak memory during CSV import. Check totals, ordering and malformed rows on both small and large files.”
- “Investigate the regression in checkout time. Use the local fixtures, preserve retries and measure until the receipt is visible.”

The skill follows the operation through completion. It checks correctness, compares equivalent work and reports uncertainty when the difference could be noise. See the [diagnostic checklist](references/patterns.md) and [profile guide](references/profiles.md).

## Optional command timer

Python 3.7+ with the standard library. Run only commands you can safely repeat. Each warmup also runs the command. The timer discards stdout. Check results separately.

```sh
python3 scripts/measure.py --runs 6 --warmup 1 -- ./before input.csv ::: ./after input.csv
```

With two variants, this example executes **14 commands**. Each runs in a fresh process. Add `--json` or `--timeout 30` before `--` as needed. The [measurement guide](references/measure.md) explains the metrics, limits and interpretation.

## Verify and package

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build_skill.py
```

The versioned installer is written to `dist/`. GitHub Actions tests each push and pull request. Publishing a release with a tag matching `v<VERSION>` attaches the verified ZIP. The [performance exercises](tests/performance_cases.md) are separate from automated tests and are excluded from the installer.

## License

Choose [MIT](LICENSE-MIT) or [Apache 2.0](LICENSE-APACHE).
