# Proposal

## Why

`prune` 动词已落地，但**镜像面仍是桩**，规范义务没有真实执行通道：

- `deploy/deploy.sh:1864-1883` 的 `_prune_images` 目前只读环境变量 `PRUNE_CANDIDATES`（占位通道）：无值即记「空集」，有值且 `--yes` 也只输出「未执行——候选判据（§3.2 四步）待补」，始终不产生删除与四态。
- 规范侧**已成文**：`norms/flow/AGENTS-deploy.md` §3.2 已定义 `prune` 三条（候选由调用方显式指认 / 保留集 ⊇ 引用快照 ∪ 镜像清单全集 ∪ 显式保留 / 删除证据与四态同 `recycle` 第 4 步，`:154-158`）。缺的是实现，不是判据。
- 看管标准已把清理义务挂到该动词：`norms/flow/governance-standards.md:67`（[必须] 经标准入口 `prune`，入口未暴露才记原因）与 `:109`（失败 / 未暴露记原因继续）。实现缺失使这条义务每轮只能落成「记原因跳过」（台账 F-53，治理轮 20261115-164949 实证）。

## What Changes

- **候选通道显式化**：`prune` 增 `--candidate <ref>`（可重复）与 `--candidates-file <path>`（每行一个 ref）；既有 `PRUNE_CANDIDATES` 环境变量保留为兼容通道。落实 §3.2「候选由调用方显式指认」。
- **保留集三段**：引用快照（复用 `recycle` 第 2 步的采集实现）∪ 镜像清单全集（本仓无声明键 = 空集，来源做成可注入接口）∪ `--keep <ref>`（可重复）显式保留项。
- **删除与四态**：候选先解析为 digest（复用 `_recycle_image_digest` 的 registry 解析与 rc 语义），再复用 `deploy.sh:2115-2126` 的 `DELETE manifests/<digest>` + 事后复验；逐项报**已回收** / **已不存在** / **仍被引用**（veto 命中并注明来源）/ **删除失败**，任一失败非零退出。
- **空集与不可得两分**：本仓镜像清单为空 → 候选空集记 `not_applicable`（事实，非未观测）；引用快照取不到 → 候选一律「判据不可得」不删（同 §3.2 第 2 步精神）。
- **规范只把入参面写实**：§3.2 `prune` 段补候选通道与 `--keep` 形态；`governance-standards.md` 补「入口返回四态时 tidy 的记账形态」，判据不动。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——实现补全与入参面显式化，`prune` 判据与 `recycle` 四步均不改）

## Impact

- `deploy/deploy.sh`（`verb_prune` 入参面、`_prune_images` 实现）
- `deploy/tests/entry-contract.test.sh`（prune 镜像面契约用例组）
- `norms/flow/AGENTS-deploy.md`（§3.2 `prune` 段补入参形态）
- `norms/flow/governance-standards.md`（tidy 调用点的四态记账形态）
- 台账承接：F-53（`add-entry-prune-verb`）；余项证据 = 已归档 `closeout-reclaim-channel` 的 tasks 6.1 / 6.2

## 上游引用

- 清理判据与四态：`norms/flow/AGENTS-deploy.md` §3.2
- `prune` 动词定位（可选抓手、供看管 skill 人工确认后驱动）：同文件 §一
- 看管侧清理义务与失败纪律：`norms/flow/governance-standards.md` §四 / §五
- 镜像引用不可变与清单口径：`norms/flow/AGENTS-deploy.md` §十（就绪面）
- 先例：`closeout-reclaim-channel`（`prune` 动词落地，本 change 补其镜像面余项）

## 触碰路径

```text
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
norms/flow/AGENTS-deploy.md
norms/flow/governance-standards.md
```
