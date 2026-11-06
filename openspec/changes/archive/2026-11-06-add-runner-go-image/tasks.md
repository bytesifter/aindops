# Tasks

> 文档影响分析（`norms/AGENTS-docs.md` §三）：本 change 命中「能力契约变更」行 → 契约面 = `skills/and-machine-manage/references/machine-standards.md` §4.14（runner 镜像的键集与栈），见任务 3.1；`SKILL.md` 无需改动（参数面未变）。技能 `metadata.distribute: false`，无下游承接项。
> 上游引用完整性（`norms/AGENTS-project.md` §6.3）：上游 = `norms/agents-defaults.yaml` 的 `toolchain.go`（版本单点）、`skills/and-machine-manage/references/machine-standards.md` §4.14 / §4.7（四闭合）、`norms/AGENTS-deploy.md` §十（镜像引用不可变）。无缺层。

## 1. 声明面（defaults 六键）

- [x] 1.1 编写测试：`tests/runner-images.test.sh` 扩展到 `runner_go_base` / `runner_go_image` 两键，并新增「`runner_go_base` / `runner_go_image` 的版本段 == `toolchain.go`」对齐断言（现为四键、无对齐断言）。验证：改动前该组断言为红
- [x] 1.2 实现：`norms/agents-defaults.yaml` machine 段登记 `runner_go_base: golang:1.27`（官方镜像无 `slim` 变体）、`runner_go_image: andops/runner-go:1.27`，注释同步为 python / node / go。验证：1.1 该组转绿

## 2. 构造与转发链

- [x] 2.1 编写测试：扩展 `tests/runner-images.test.sh` 的（b）六键 fail-fast、（e）三段 `FROM ${BASE}`、（g）`AM_MACHINE_ENV_KEYS` 含 `RUNNER_GO_*`；新增「Go Dockerfile 走 GOPROXY 加速源且不 `apt install golang`」断言。验证：改动前为红
- [x] 2.2 实现：`scripts/provision/prepare-runner-images.sh` 增第三段 `build_runner`（基座自带 go，只补 bash / ssh / git / curl / jq + `GOPROXY`）；`scripts/lib/common.sh` 的 `AM_MACHINE_ENV_KEYS` 增补 `RUNNER_GO_BASE` / `RUNNER_GO_IMAGE`。验证：2.1 全绿

## 3. 判定与标准

- [x] 3.1 实现：`scripts/checks/check.sh` 的「测试runner镜像」判定项纳入 `RUNNER_GO_IMAGE`（tag 级、缺任一即 FAIL 且点名）；`references/machine-standards.md` §4.14 由四键 / 两栈改为六键 / 三栈，并更新元数据。验证：`tests/runner-images.test.sh` 的判定项断言与 defaults 断言全绿；`check_norms.py` 对 `machine-standards.md` 无新增问题
- [x] 3.2 编写测试：断言 `check.sh` 对三镜像逐一点名（缺 go 时 FAIL 文案含 `RUNNER_GO_IMAGE`）。验证：`runner-images.test.sh` 覆盖该文案路径

## 4. 副本同步与回归

- [x] 4.1 文档：`.opencode/skills/and-machine-manage/` 副本同步（`references/` / `scripts/` / `tests/`），保持与 `skills/` 逐字一致。验证：`diff -rq` 两份目录无差异
- [x] 4.2 回归：跑 `skills/and-machine-manage/tests/` 全套与 `skills/_shared/tests/check_skill_contracts.py`、`check_norms.py`。验证：全部退出 0；既有 python / node 两段镜像契约零变更
- [x] 4.3 落地供给：在 101 上 `machine.sh repair --only ensure-runner-images`（不触发 `ensure-k8s`），随后 `check`。验证：`测试runner镜像` PASS 且点名三个镜像；无集群重建、无确认单
