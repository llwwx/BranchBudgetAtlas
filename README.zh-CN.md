<div align="center">

<img src="assets/banner.zh-CN.svg" alt="BranchBudgetAtlas · 两条路线都花费 5，只有一条选中必做任务 b" width="100%">

**计算必做任务及其依赖所需的预算，比较两种调度顺序分别能完成哪些任务。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/BranchBudgetAtlas/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

两套计划都能把预算用完，关键是**最后 3 个单位分给谁**。先按同一份依赖图对照两种调度顺序，再批准方案。

[查看英文桌面截图](assets/browser.png)

## 一分钟上手 · 避免高优先级支线抢走必做任务的预算

预算 5 只能支付 `root` 的 2 和一个后续任务的 3。设置 `"plan_mode":"required_first"`，必做的 `b` 将先于可选的 `a` 执行。打开[演示](demo/index.html) 对比 **Flagged fixture** 与 **Required first**。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python branchbudgetatlas.py examples/mandatory_path.json --json
```

[完整输入](examples/mandatory_path.json) · [完整报告](examples/mandatory_path.report.json) · 退出码 `0` · `details.trace`

```json
[{"task": "root", "cost": 2, "remaining": 3}, {"task": "b", "cost": 3, "remaining": 0}]
```

`required_closure` 收录所有必做任务和传递依赖，共享前置任务只计一次。集合中就绪的任务优先，按优先级降序、ID 升序排列。`required_cost` 是完成全部必做任务的最低预算，`shortfall` 是缺口。预算不足时尽可能调度。默认 `priority` 保留原有贪心顺序。两种策略均不保证总效用最优。

<img src="assets/demo.zh-CN.svg" alt="mandatory_path.json 的终端结果及退出码 0" width="100%">

## 为什么用 BranchBudgetAtlas

- 子任务过早进入队列。
- 高优先级任务占用预算。
- 必需分支没有执行。

<img src="assets/concept.zh-CN.svg" alt="两条路线都花费 5，只有一条选中必做任务 b" width="100%">

`root` 花费 2 后只能再运行一个子任务。按优先级会选择 `a`，必做优先则把余下的 3 留给 `b`。网页预算改为 **4** 后可查看 1 个单位的缺口。

## 快速开始

下载仓库后，在浏览器中打开 [demo/index.html](demo/index.html)，可选择内置样例或直接修改输入。 网页版使用 ASCII 任务标识以保证排序一致。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python branchbudgetatlas.py examples/clean.json
python -m pip install .
branchbudgetatlas examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
branchbudgetatlas examples/flagged.json
```

## 工作原理

所有依赖完成后，任务才会就绪。默认策略在预算允许的就绪任务中先选高优先级者，同级按 ID 字典序升序选择。每次扣除固定成本，直到没有可负担的就绪任务。报告会区分依赖受阻和预算不足。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "tasks": 3,
  "selected": 1,
  "spent": 2,
  "remaining": 0,
  "required_unmet": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
branchbudgetatlas examples/clean.json --json > report.json
```

## 输入与输出

`tasks` 含 1 至 2,000 项，`id` 为唯一非空字符串。`deps` 列表引用已有 ID，不可重复，依赖图不得有环。`budget` 和各项 `cost` 均为 0 至 10¹² 的整数，`priority` 为 −10⁹ 至 10⁹ 的整数。布尔字段 `required` 默认为 `false`。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `budget` | `8` | `5` |
| `tasks` | 数组 (3) | 数组 (3) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `tasks` | `3` | `3` |
| `selected` | `3` | `2` |
| `spent` | `8` | `5` |
| `remaining` | `0` | `0` |
| `required_unmet` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
branchbudgetatlas [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

只有跳过必做任务才会导致计划检查失败。贪心回放假定入选任务都成功，不模拟并发执行，也不保证总收益最大。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
