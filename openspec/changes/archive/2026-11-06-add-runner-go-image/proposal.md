# Proposal

## Why

平台声明了 Go 技术栈，却没有 Go 的测试执行载体——这是**声明面与供给面不一致**，在 `norms/agents-defaults.yaml` 里可以直接量出来：

- `toolchain.go: "1.27"` 已声明；`machine` 段的 runner 镜像却只有 `runner_python_*` / `runner_node_*` 两套；
- `scripts/provision/prepare-runner-images.sh` 只构建 python、node 两个镜像；
- `deploy/deploy.sh:503` 的 `job_image_for()` 按 app 名硬编码：`cli` → node，**其余一律 → python**。Go 项目的测试因此会跑在 **python 镜像**里——没有 `go` 命令，`go test` 根本不存在。

这不是「缺一个镜像」的观感问题，而是四闭合（`references/machine-standards.md` §4.7）里的**构造环断裂**：Go 测试载体既未构造、也未判定、也无从播报，一旦某个 Go 项目按 `shared-runner` 载体接进来，测试只能以「命令不存在」失败，而机器侧就绪判定照样报绿。

2026-11-05 在 101 上的实测上下文：`check` 30 项 PASS、仅 `算力限额:buildkitd` FAIL；同一轮里 `repair` 因计划恒含 `ensure-k8s` 而 HOLD（后果 = 重建集群、抹除 6 个租户 ns）。也就是说，**在 `add-capability-unit-selection` 之前，连「只补一个 runner 镜像」都做不到**——那正是先做它的原因，本 change 依赖它提供的窄路径。

## What Changes

`skills/and-machine-manage/`（含 `.opencode` 副本）+ `norms/agents-defaults.yaml`：

- **声明**：`machine` 段新增 `runner_go_base: golang:<toolchain.go>`（go 官方镜像无 `slim` 变体，故不带变体后缀）与 `runner_go_image: andops/runner-go:<toolchain.go>`，与 `toolchain.go` 对齐（tag 不可变，`norms/AGENTS-deploy.md` §十）。
- **构造**：`prepare-runner-images.sh` 增第三段 runner（Go 栈：基座自带 go 工具链，只补 bash / ssh / git / curl / jq 与 `GOPROXY` 加速源），仍走「基座先转存本地 registry → 构建只认本地源」的既有路径。
- **判定**：`check.sh` 的「测试runner镜像」判定项纳入 `RUNNER_GO_IMAGE`（tag 级），缺任一镜像即 FAIL 并指向 `ensure-runner-images`。
- **转发链**：`common.sh` 的 `AM_MACHINE_ENV_KEYS` 增补 `RUNNER_GO_BASE` / `RUNNER_GO_IMAGE`（否则目标机侧 fail-fast 取不到值）。
- **标准**：`references/machine-standards.md` §4.14 由「四键 / python + node 栈」改为「六键 / python + node + go 栈」。
- **测试**：`tests/runner-images.test.sh` 扩展到六键 / 三段 Dockerfile，并新增「Go runner 版本与 `toolchain.go` 对齐」断言。

## Capabilities

### New Capabilities

（无——能力行为随包维护在 `skills/and-machine-manage/references/machine-standards.md`；`openspec/` 不设 specs，依据 `AGENTS.md` §六.9，`.openspec.yaml` 置 `skip_specs: true`）

### Modified Capabilities

（无——同上）

## Impact

- **改动面**：`norms/agents-defaults.yaml`（machine 段两键）、`skills/and-machine-manage/` 的 `references/machine-standards.md`、`scripts/lib/common.sh`、`scripts/provision/prepare-runner-images.sh`、`scripts/checks/check.sh`、`tests/runner-images.test.sh`；`.opencode/` 副本同步。
- **依赖**：本 change 的落地供给依赖 `add-capability-unit-selection`（`--only ensure-runner-images`）；本分支基线已含该 change。
- **不分发**：`metadata.distribute: false`，无下游项目承接项。
- **刻意不做（另案）**：入口侧按语言选镜像——`deploy.sh` 的 `job_image_for()` 与 `deploy/project.yaml` 的 `test_units` schema 需要「工具链 / 语言」声明字段，属项目部署域主题；未做之前，Go 项目仍需入口侧显式指定镜像，本 change 只保证**镜像存在且被判定**。
- **磁盘**：新增一个本地镜像（`golang` 基座 + Go runner），占用随基座大小增长；buildkit GC 策略（§4.6）已覆盖构建缓存，registry 数据属机器存活期资产（§五）。
