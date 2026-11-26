# Proposal

## Why

回收前置判据① 的「gitignore 覆盖」探针探的是**目录本身**：本树实测 `git check-ignore -q -- .pytest_cache` 返回 rc=1（不被忽略），而 `git status --ignored` 却把 `.pytest_cache/` 显示为 `!!`——因为忽略来自 pytest 自写的嵌套 `.gitignore`（内容 `*`），只覆盖目录内的文件。仓库 `.gitignore` 没有 `pytest` 条目。同一例外在不同缓存目录上给出两种结论，判断依赖实现细节而非可复核事实。

## What Changes

- `.gitignore` 补齐白名单里尚无条目的三个目录：`.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/`（`node_modules/`、`__pycache__/` 已在）。目录本身被忽略后，判据① 的目录级探针直接成立。
- `norms/core/safety-redlines.md` 判据① 例外条把探针口径写死为两档：① 目录级 `git check-ignore -q -- <目录>`；② 目录级不成立时，目录内任取一真实文件的文件级探针 `git check-ignore -q -- <目录>/<文件>`。两档其一成立即算「被覆盖」，并在报告注明用的是哪一档。
- 改核心层后重生成快照（`skills/_shared/sync_core_snapshot.py`），`check_core_snapshot.py` 对拍为绿。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改判据探针口径与仓库忽略面，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 规范：`norms/core/safety-redlines.md`（判据① 例外条）。
- 快照：`skills/_shared/references/safety-redlines.md`（生成产物，不手改）。
- 仓库：`.gitignore`（三条忽略条目）。
- 行为：`and-feature-discard` 的通道 2 判定在 `.pytest_cache/` 等目录上不再依赖嵌套 `.gitignore` 的副作用。

## 触碰路径

```text
.gitignore
norms/core/safety-redlines.md
skills/_shared/references/safety-redlines.md
```
