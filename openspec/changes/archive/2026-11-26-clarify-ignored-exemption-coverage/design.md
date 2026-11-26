# Design

## Context

- 判据① 例外条（`norms/core/safety-redlines.md` §三）现有三前提：目录被 `.gitignore` 覆盖（`git check-ignore -q -- <路径>` 抽样）、目录内无受跟踪文件、报告逐目录列文件数与「工具生成」依据。
- 本树实测：`git check-ignore -q -- .pytest_cache` → rc=1；`git status --ignored` → `!! .pytest_cache/`；仓库 `.gitignore` 无 `pytest` 条目，忽略来自 `.pytest_cache/.gitignore`（pytest 自写 `*`）。
- `.gitignore` 现有条：`node_modules/`、`__pycache__/`、`temp/`；缺 `.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/`。

## Goals / Non-Goals

**Goals:**

- 判据① 的「被覆盖」在五种白名单目录上都由**可机械复核的探针**给出，且同一目录在不同机器上结论一致。

**Non-Goals:**

- 不扩大例外白名单（不新增目录类别）。
- 不放宽逐件 blob 证据要求（判据① 只是「免逐件」的窄例外）。
- 不改 `temp/` / `runs/` / `build/` / `dist/` 的禁令。

## Decisions

### D1 补仓库 `.gitignore`，不把探针改成「只认文件级」

补三条忽略条目后，目录级探针 `git check-ignore -q -- <目录>` 直接成立，且 `.gitignore` 随仓库分发 → 目标机工作树同样生效。备选（只改探针口径、不补 `.gitignore`）会让每个新缓存目录都要在探针层解释一次，且 `git status` 的 `!!` 与 `check-ignore` 的 rc 继续分裂。

### D2 探针保留文件级回退

目录级探针仍可能因工具自建的嵌套 `.gitignore` 而不成立（未来新增目录未必已补仓库条目）。文件级探针（目录内任取一真实文件）能覆盖这类情形，但**必须在报告注明用的是哪一档**，避免「看起来通过、实际靠嵌套文件」的隐形依赖。

### D3 改 core 后重生成快照

`safety-redlines.md` 属核心层，skill 侧副本是生成快照。改正文后跑 `skills/_shared/sync_core_snapshot.py`，以 `check_core_snapshot.py` 对拍为绿；[禁止] 手改 `skills/_shared/references/safety-redlines.md`。

## Risks / Trade-offs

- [Risk] 白名单外的缓存目录（如 `.tox/`）只能走文件级探针 → Mitigation：文件级探针已覆盖；新增目录类别需另开 change 改白名单（不在此处顺手扩）。
- [Risk] 误把人工产物目录纳入白名单 → Mitigation：三前提②「目录内无受跟踪文件」与「工具生成」依据仍在，报告逐目录列明。
- [Trade-off] 补 `.gitignore` 会让这些目录在本仓不再显示为未跟踪 → 这正是预期（它们是工具缓存，不是工作区内容）。
