# Tasks

## 1. 扫描面与残留

- [x] 1.1 `check_skill_contracts.py` 的 `SCAN_GLOBS` 增 `.dsh/andops.yaml`、`.dsh/machines/**`、`deploy/**/*.md`、`deploy/**/*.sh`、`cli/templates/**`、`cli/src/**/*.ts`；确认 `.dsh/` 只按精确文件纳入，镜像副本不扫。
- [x] 1.2 清 `.dsh/andops.yaml` 三处旧名注释（改指 `and-machine-provision` / `and-env-diagnose` / `and-localenv-clean`）。
- [x] 1.3 清 `deploy/README.md:53`、`deploy/deploy.sh:636/1895` 的旧名与失效标准文件指针。
- [x] 1.4 `norms/core/retired-names.yaml` 文件头扫描范围说明与实现对齐，并补 `and-machine-manage` 边界说明。
- [x] 1.5 验收：`python skills/_shared/tests/check_skill_contracts.py` rc=0；全仓旧名（`and-machine-manage` / `and-env-ready` / `and-localenv-govern`）在扫描面与新增面上 0 命中（台账 / 历史文档豁免除外）。
