# BranchBudgetAtlas

**Calculate which dependency-closed tasks fit a fixed fanout budget.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) directly in a browser and modify inputs. All processing is local; the branch browser demo restricts identifiers to ASCII for portable ordering.

![Actual browser demo](assets/browser.png)

## Why

Simulate a deterministic ready-queue policy on a DAG: always dispatch the highest-priority ready feasible task, debit its declared cost, stop when no ready task fits. Explain skipped tasks and blocked descendants. All dependencies must be complete, not just started.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
branchbudgetatlas examples/clean.json
branchbudgetatlas examples/flagged.json --json
```

Or run without installing: `python branchbudgetatlas.py examples/clean.json`.

## Input contract

budget integer, tasks [{id,cost>=0,priority integer,deps:[IDs],required bool optional}]; max 2000 tasks, acyclic. Tie-break ID lexical. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from branchbudgetatlas import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
tasks: 3
selected: 3
spent: 8
remaining: 0
required_unmet: 0
exit: 0
```
### Flagged fixture

```text
tasks: 3
selected: 2
spent: 5
remaining: 0
required_unmet: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Greedy policy replay, not global utility maximization or actual concurrent scheduling. Costs are fixed nonnegative units; all selected tasks are assumed successful.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
