# Proposal

## Why

旧名扫描面（`check_skill_contracts.py` 的 `SCAN_GLOBS`）只覆盖 `AGENTS.md` / `README.md` / `cli/README.md` / `norms/**` / `docs/**` / `skills/**`，而退役旧名仍活在活跃面：

- `.dsh/andops.yaml:9/12/19/21`：`and-machine-manage` / `and-env-ready` / `and-localenv-govern`
- `deploy/README.md:53`：`and-machine-manage`
- `deploy/deploy.sh:636`（`reason` 文案）与 `:1895`（注释）：`and-machine-manage provision` / `machine-standards.md §4.14`

守卫扫不到这些位置，因此旧名持续残留；其中 `deploy.sh` 的 `reason` 是用户可见文案，会把人指向已退役的 skill 与已不存在的标准文件。

## What Changes

- `SCAN_GLOBS` 精确扩充：`.dsh/andops.yaml`、`.dsh/machines/**`、`deploy/**/*.md`、`deploy/**/*.sh`、`cli/templates/**`、`cli/src/**/*.ts`；[禁止] 整目录扫 `.dsh/`（镜像 skill 副本会大量误报）。
- 同轮清残留：`.dsh/andops.yaml` 三处注释、`deploy/README.md:53`、`deploy/deploy.sh:636/1895`。
- `norms/core/retired-names.yaml` 文件头的扫描范围说明与实现对齐；补 `and-machine-manage` 的边界说明（它既是历史 new 值、也是现行旧名）。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；本 change 属守卫扫描面与残留清理，置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `skills/_shared/tests/check_skill_contracts.py`（扫描面）
- `.dsh/andops.yaml`、`deploy/README.md`、`deploy/deploy.sh`
- `norms/core/retired-names.yaml`（说明）

依赖：排在 `align-norm-tiers` 之后，扫描面按迁移后的 `norms/core` / `norms/flow` 布局配置。

## 触碰路径

```text
skills/_shared/tests/check_skill_contracts.py
.dsh/andops.yaml
deploy/README.md
deploy/deploy.sh
norms/core/retired-names.yaml
```
