# Tasks

## 1. 忽略面补齐

- [x] 1.1 `.gitignore` 增 `.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/` 三条（放在 Python 缓存条目旁）。验收：`git check-ignore -q -- .pytest_cache/`、`-- .ruff_cache/`、`-- .mypy_cache/` 三条均 rc=0（**带尾斜杠**，目录不存在也可判）。
- [x] 1.2 确认新增条目不影响既有忽略面。验收：`git status --porcelain` 未见意外消失或新增的未跟踪件（本轮仅 `.gitignore` 与规范 / 快照 / 工作台产物变化）。

## 2. 判据正文与快照

- [x] 2.1 `norms/core/safety-redlines.md` 判据① 例外条改写探针口径为两档（目录级 `-- <目录>/` → 文件级 `-- <目录>/<文件>`），并要求报告注明档位。验收：`python skills/_shared/tests/check_norms.py .` 0 error。
- [x] 2.2 跑 `python skills/_shared/sync_core_snapshot.py` 重生成快照。验收：`python skills/_shared/tests/check_core_snapshot.py` 输出 `[core-snapshot] OK（权威对拍；快照 19 件）`。

## 3. 行为验收

- [x] 3.1 三个白名单目录逐个跑目录级探针，全部 rc=0；另造一个目录内文件跑文件级探针，亦 rc=0。验收：命令输出与判据两档描述一致（实测：目录级三态 rc=0，文件级 `git check-ignore -v` 指向 `.gitignore:16:.pytest_cache/`）。
- [x] 3.2 按判据① 三前提写一段报告样例（目录 `.pytest_cache/` / 文件数 / 档位「目录级」/ 工具生成依据），确认可被 `and-feature-discard` 通道 2 直接引用、无需再解释覆盖来源。验收：样例含四要素（目录、文件数、档位、工具生成依据）。

## Workflow follow-up

- 下一轮 `and-feature-discard` 实跑时确认通道 2 在 `.pytest_cache/` 上不再依赖嵌套 `.gitignore` 的副作用，并在其报告中记一行档位。
