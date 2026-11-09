# Proposal

## Why

115 近期可用性不稳（`dev-notes/governance/20261108-161940.md` 会话台账：「and-machine-manage 查 31.115 卡住」等多条 115 侧会话证据），用户裁决过渡期把 andops 缺省目标机临时切回 101，维持交付节奏；115 恢复后翻回。机器声明面原生支持每仓绑定（`.opencode/machines/active` 指针 + `<名>.env`，判据 `./norms/AGENTS-deploy.md` §九），改绑是纯声明操作、零新机制；本次与 11-06 永久改绑（`rebind-andops-machine-115`）的差异仅在**临时性**——101 是共享宿主（mynewapi / myagent 租户在住），分摊约定暂时让位于可用性，临时接受三租户并存，且 115 侧不做清场（回归目标）。

## What Changes

- `.opencode/machines/active`：`115` → `101`；`115.env` 保留不动（115 仍是声明实体与回归目标）
- 临时改绑说明落盘 `dev-notes/analysis/`：动机、回归条件（115 可用性恢复并验证后翻回）、盲区口径（临时期间 115 非缺省，看管 / 观测 115 显式 `--machine 115`）、回程义务（对称小 change：指针翻回 + 101 派生对象对账清理）
- 执行序（由任务承载，顺序是刻意的）：
  1. 探底前置：`and-machine-manage check --machine 101` + and-env-ready 配置面诊断——101 已知存量债务三条（buildkitd 配额 / GC 收敛超标 / 执行器指标，2026-11-08 qualify 报告记账）是否阻塞 qualify 部署，翻指针前核实
  2. 声明变更（分支上）：翻指针 + 说明落盘
  3. 声明面暴露核查：全仓检索硬编码 `active=115` / `192.168.31.115` 假设并按意图裁决（11-06 反向检索先例：实现面零命中）+ 本分支全量测试套件
  4. 分支闭环：qualify / admit 按既有流程执行，本分支的 qualify 部署即落到 101，端到端验证
- 与 11-06 永久改绑的**仪式裁决差异**（临时性使然，逐条有意）：不新增机器声明（`101.env` 一直在）；**不清理** 115 上 andops 既有对象（含 6 个待人工裁决的已合并脏 worktree 残影——维持 2026-11-08 治理裁决，不因改绑加速或搁置）；全量套件于 101 的证据由本分支 qualify 顺带产出

## Capabilities

### New Capabilities

（无——本 change 为声明面配置 + 操作序列，不引入新的系统行为。）

### Modified Capabilities

（无——无 spec 级行为变化；本仓 `openspec/` 不承载 specs（`AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。机器声明面的规则正文权威在 `./norms/AGENTS-deploy.md` §九，本次不改其任何内容。）

## Impact

- **声明面**：`.opencode/machines/active` 一行（115 → 101）+ `dev-notes/analysis/` 一份临时改绑说明。这是本 change 唯一的入库文件变更。
- **无代码变更**：norms / skills / cli / deploy/ 均不动。
- **运行面行为变化（非代码）**：入口与 `and-machine-manage` 的缺省目标机随 active 翻为 101——`REGISTRY=192.168.56.101:5000`、外部入口基域名变 `*.192.168.56.101.nip.io`（115 的 host 失效）；治理 115 须显式 `--machine 115`（§九「缺省 = active」既定语义，非异常）。
- **101 运行面后果**：andops 与 mynewapi / myagent 三租户并存（分摊约定暂时让位）；期间构建镜像落 101 仓，回程时 101 的 andops 镜像 tag 与外部入口 host 成派生残留，由回程 change 对账清理（11-06 tidy 先例）。`101.env` 的 `OWNER_GATE=on` 保持机主闸门；本 change 不触发 provision——`ensure-k8s` 语义为无条件 reset 重建，会摧毁 101 上全部租户 ns，[禁止] 在本 change 执行。
- **回程义务**：115 可用性恢复后对称小 change 翻回 + 101 派生对象对账；本 change 只成文义务，不执行回程。
- **潜在暴露**：若存在硬编码「本仓 active = 115」的测试或脚本假设，全量测试与 101 上的首次部署会当场暴露；届时按其意图裁决（fixture 化或跟随声明面）。
