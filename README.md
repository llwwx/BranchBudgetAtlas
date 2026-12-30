<div align="center">

<img src="assets/banner.svg" alt="BranchBudgetAtlas · Both plans cost five, only one includes required task b" width="100%">

**See which required tasks and dependencies fit a budget, then compare two scheduling orders.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/BranchBudgetAtlas/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

The budget can reach zero in two ways. **Who gets the last three units?** Compare both orders on the same task graph before approving a plan.

[Open the desktop preview](assets/browser.png)

## One minute · Protect a required task from a higher-priority sibling

A budget of 5 pays for `root` (2) and one task (3). With `"plan_mode":"required_first"`, mandatory `b` runs before optional `a`. Compare **Flagged fixture** and **Required first** in the [demo](demo/index.html).

Run from the checkout with Python 3.11+. No install needed.

```bash
python branchbudgetatlas.py examples/mandatory_path.json --json
```

[Input](examples/mandatory_path.json) · [Full report](examples/mandatory_path.report.json) · Exit `0` · `details.trace`

```json
[{"task": "root", "cost": 2, "remaining": 3}, {"task": "b", "cost": 3, "remaining": 0}]
```

Each required task and its transitive prerequisites enter `required_closure` once. Ready tasks in this set run first, ordered by descending priority and then ID. `required_cost` is the minimum budget for all mandatory tasks, including shared dependencies. `shortfall` measures the gap. Infeasible plans are best effort. Default `priority` keeps the original greedy order. Neither strategy maximizes total utility.

<img src="assets/demo.svg" alt="mandatory_path.json · BranchBudgetAtlas terminal output and exit 0" width="100%">

## Why BranchBudgetAtlas?

- A child is ready too early.
- Higher priority work consumes the budget.
- A required branch never runs.

<img src="assets/concept.svg" alt="Both plans cost five, only one includes required task b" width="100%">

After `root` takes 2, only one child can run. The priority order picks `a`. The required-first order reserves the remaining 3 for `b`. Try **4** in the demo to see a one-unit shortfall.

## Quick start

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input. Use ASCII task identifiers for portable sorting in the browser.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python branchbudgetatlas.py examples/clean.json
python -m pip install .
branchbudgetatlas examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
branchbudgetatlas examples/flagged.json
```

## How it works

A task becomes ready only when every dependency has completed. The default policy picks the highest-priority affordable task, breaking ties by ascending ID. Each selection spends its fixed cost. The trace stops when no ready task fits and distinguishes blocked tasks from those over budget.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from branchbudgetatlas import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["budget"] = 2
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "tasks": 3,
  "selected": 1,
  "spent": 2,
  "remaining": 0,
  "required_unmet": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
branchbudgetatlas examples/clean.json --json > report.json
```

## Input and output

Supply 1–2,000 `tasks` with unique nonempty string `id` values. The `deps` list must contain distinct known IDs and the graph must be acyclic. Both `budget` and each `cost` are integers from 0 to 10¹². Each `priority` is an integer from −10⁹ to 10⁹. The optional boolean `required` defaults to `false`.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `budget` | `8` | `5` |
| `tasks` | array (3) | array (3) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `tasks` | `3` | `3` |
| `selected` | `3` | `2` |
| `spent` | `8` | `5` |
| `remaining` | `0` | `0` |
| `required_unmet` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
branchbudgetatlas [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Only a skipped required task fails the plan. This greedy simulation assumes every selected task succeeds. It neither models concurrent execution nor guarantees maximum total utility.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
