# Proposal

## Why

同名 Job 已存在时 `test --async` **静默返回旧句柄**，不报「已存在 / 不可复用」。实测：19:30 重跑返回句柄 `andops-unit-andops-e187e85d`，与 18:40 卡死的 Job 同名，`kubectl get jobs` 仍只有一个 0/1（证据 `dev-notes/feature/2026.11.16-closeout-chain-hardening/test-reports/qualify-report.md:81`）。后果是误以为提交成功、实际等一个死 Job，`wait` 表现为超长无终态（问题台账 F-60，57 [4,3,1,2,4] / P1，已派发，承接 2026.11.20-skill-input-hardening）。

机制上有两条可复现路径：① `job_submit()` 用 `kubectl apply` 投递（`deploy/deploy.sh:731-777`），同名 Job 在 spec 未变时 apply 返回成功（unchanged）而非报错——`:735` 注释「ns 内重名由 apiserver 显式报错」对 `apply` 不成立（`create` 才成立）；② 孤儿域清扫 `sweep_orphans()`（`:876-895`）只 `rm -rf` 一次性域目录、**不删 Job 本体**，清扫后 Job 仍在，重提即命中同名。两条路径都以「句柄确定（`andops-<layer>-<unit|app>-<fp8>`，`:1223`）」为前提——同分支同身份必然同名。

## What Changes

- `job_submit()` 在 `kubectl apply` 之前增**同名 Job 探测**（只读 `kubectl get job -o json --ignore-not-found`），三分支处置：
  - **查无** → 现行提交路径（行为不变）；
  - **存在且非终态** → `die`「不可复用（非终态）」+ 句柄 + 状态 + 处置指引；
  - **存在且终态（未收证）** → `die`「不可复用（终态未收证）」+ 处置指引（`test --collect --job <句柄>`——收证后即删 Job，见 `:1179-1182`）；
- **失败可见性三段**：句柄 / 现状（状态与判定依据）/ 处置（哪条命令能解），[禁止] 静默返回旧句柄、[禁止] 用「提交失败」这类不含处置的笼统文案；
- 探测落在共用底座（`job_submit`），同步 `job_run` 与异步 `test --async`（unit / systest / static）**同款生效**——收窄点不是单条路径；
- 契约测试新增离线组（假 `kubectl` PATH 桩，沿用 `(5)` 组桩基建，`deploy/tests/entry-contract.test.sh:95-251`）：查无 → 提交并出新句柄；非终态 → 非零退出 + 文案含句柄；终态 → 非零退出 + 文案含 `collect` 指引；`wait` / `collect` 行为不变；
- `deploy/README.md` 动词表 `test` 行补一句「同名句柄存在时拒复用（非终态 / 终态未收证）」，使消费方知道这不是可重试的瞬时错误。

不改：`sweep_orphans` 清扫语义（只清域不删 Job，记为放大源而不在本 change 扩面）；句柄编制规则；`ttlSecondsAfterFinished` 取值；`wait` / `collect` 的判定逻辑。

不新增 spec：本仓不设 specs（根 `AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 已声明 `skip_specs: true`（`.openspec.yaml`）：本仓不承载 specs（根 `AGENTS.md` §六.9），交付面为部署入口脚本行为 + 离线契约测试，无 spec 级行为变化，本小节留空。）

### Modified Capabilities

（无——同上；入口行为契约落 `deploy/README.md` 与脚本注释，不建 spec delta。）

## Impact

- `deploy/deploy.sh`：`job_submit()`（`:731-777`）增前置探测与三分支；`job_poll()` 等判定函数不动；`:735` 的错误注释改正（`apply` 语义 vs `create` 语义）；
- `deploy/tests/entry-contract.test.sh`：新增离线契约组（假 `kubectl` 桩，同 `(5)` 组形态），覆盖三分支 + `wait` / `collect` 回归；
- `deploy/README.md`：`test` 动词行补拒复用口径；
- 上游：`dev-notes/issues.md` F-60 行（状态推进归 master 侧台账单写者，不在本 change 任务内）；上游缺层——无独立技术方案文档，上游 = 台账行（F-60）+ `deploy/README.md` 入口契约 + `job_submit` 现行实现；
- 同批关联：无强依赖；`and-feature-qualify` / `and-feature-admit` 的异步验证流程按本 change 的拒复用语义取句柄（文档同步一句，不改流程）。
