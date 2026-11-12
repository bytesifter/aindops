# Proposal：close-async-evidence

## Why

收口链路已把长动作统一为异步（`test --async` → `wait --job` → 收证），但这条链路的**证据闭环**有三处断点，且三条都已登记在 `docs/roadmap.md` §7.1（F-01 / F-20 / F-03）：

- **收不到证据**：`test --collect` 只把一次性域 `cp -R` 到 `latest/`，不调用唯一产出 `summary.json` / `report.md` 的 `evidence_emit`；而 G3 只按 `summary.json` 的指纹寻址 → 异步证据整层判 `missing`，结构性进不了准出 / 准入。
- **假绿**：容器脚本恒 `exit 0`（只把 runner 结果写进 `rc.txt`），Job `Complete` 不等于用例通过；`wait` 只读 conditions 就输出 `rc=0`，把 `runner rc=1` 吞掉（F-20 实测）。
- **e2e 必败**：e2e 步骤用字符串拼 `up --env ${envname}`；标准文本驱动 e2e 不带 `--env`，空值让 `--env` 吞掉 `--branch`，11.1 秒即失败。

三条同根：**异步链上的「事实」（`rc.txt` / junit / 一次性域）没有被接到「判定面」（wait 返回值 / `summary.json`）**，且都落在 `deploy/deploy.sh` 的 test / wait / e2e 同一轮回归里。分开修会返工——只补 collect，wait 仍假绿；只修 wait，证据仍不可寻址；e2e 不修，整条链路仍然红。

## 三条问题（已核验）

| 编号 | 现象 | 证据（短指针） | 后果 |
|---|---|---|---|
| F-01 | collect 只搬文件，不派生 `summary.json` / `report.md`；`carrier` 也未落 | `deploy/deploy.sh:795-839`（拷贝在 `:830`）；`evidence_emit` 才写 summary（`:383`）；G3 只认 `latest/<层>/<单位>/summary.json`（`skills/_shared/worktree_merge_check.py:964`） | 异步证据整层 `missing` → 准出 / 准入阻断 |
| F-20 | Job 恒 `Complete`、`rc.txt` 记 runner rc，`wait` 却只读 conditions → `rc=0` | 容器 `exit 0`（`deploy/deploy.sh:522-523`）；wait 终态输出（`:1052`）；F-20 现场 `rc.txt=runner rc=1` 而 wait `rc=0` | 消费方只信 wait 即静默放行失败 |
| F-03 | e2e 步骤串空 `--env` 吞掉 `--branch` | `deploy/deploy.sh:958`；标准文本只写 `test --layer e2e`（`skills/and-feature-qualify/references/verify-standards.md:128`） | e2e 必失败，端到端层证据长期缺失 |

**同批修（不单列编号）**：同步路径的 `rc` 是聚合变量，却参与单单位判定（`deploy/deploy.sh:842` / `:898` / `:931`），前一个单位失败会污染后续单位的证据状态；抽派生函数时一并纠正。

## What Changes

- **collect = 收证即派生**：抽 `derive_verdict`（同步「诚实判定五关」的唯一实现），collect 从句柄解析 layer / unit、校验 `fp8` 指纹、派生 `summary.json` + `report.md`、`carrier` 取自声明面 `test_units`、原始 junit / rc.txt / suites.* 归档 `runs/`；`latest/` 只留双文件（对齐 `skills/_shared` 与 `norms/AGENTS-test.md` §3.2 的既有契约，属修复不是新增）。
- **wait 让失败不可被掩盖**：终态读一次性域内 `rc.txt`，JSON 增 `runner_rc`（缺失为 `null`）；退出码 `0` 仅当 Job `Complete` 且（`runner_rc` 缺失或 `=0`），`Complete + runner_rc≠0` → 退出 `1` 并给出 reason。**BREAKING**：`wait` 的退出码词汇（0/1/2/3）不变，但「Job 完成且 runner 已报失败」的取值由 `0` 变为 `1`；消费方从「Job 完了」升级为「Job 完了且未观测到测试失败」。
- **e2e env 解析 + 健壮传参**：`--env` > `deploy/envs/` 唯一 `*.env`（排除 `example.env` / `*.local.env` / `*.secrets.env`）> 快速失败（列出可选环境）；步骤改为数组 / 函数传参，空值不再改变参数结构；标准 §六 补 `--env <活跃环境>`。
- **契约测试升级**：collect 双文件 / 字段 / `runs` 归档 / 指纹拒绝；wait 的 `runner_rc` 与失败退出；e2e 缺省 env 与多 env 快速失败；同步「前失败后通过」回归。
- **skill 接线**：`and-feature-qualify` / `and-feature-admit` 的异步流程补 `--collect` 步骤，判定读 `summary.json`。
- 本仓仍 `skip_specs: true`。

## Capabilities

> `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`，行为契约归 `norms/AGENTS-deploy.md` 与 `deploy/README.md`。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 入口 | `deploy/deploy.sh`（collect 派生、wait 事实面、e2e env、派生函数抽取） | 1 文件 |
| 契约测试 | `deploy/tests/entry-contract.test.sh`（10 / 11 / 新增 e2e env 组） | 1 文件 |
| 规范 | `norms/AGENTS-deploy.md` §三（wait / collect 语义） | 1 文件 |
| 技能 | `and-feature-qualify` / `and-feature-admit` 的 SKILL 与 `verify-standards.md`（collect 步骤、e2e env） | 3 文件 |
| 文档 | `deploy/README.md` 动词表、`docs/roadmap.md` §7.1 三行状态与去向 | 2 文件 |
| 不在本 change | `static --async` 支持、`check --env` 参数顺序、F-19 迁面残留 | 另立 / 已另立 |

**上游引用（细化链）**：愿景 = `docs/roadmap.md` §7.1（F-01 / F-20 / F-03，本 change 即其「去向」）；架构 = `docs/architecture/data.md` §4 证据落点与 `runs/` 留档（本条修复后即与架构一致，无需改架构）；技术方案 = `docs/technical/` 无部署域 topic，按 `norms/AGENTS-project.md` §6.3「常规修正允许显式标注该层不存在」处理。

## 风险

- `wait` 退出码语义扩展可能被误读为「wait 可直接作判定」→ 规范写死「判定唯一输入 = collect 后的 `summary.json`」，`runner_rc` 只是事实。
- 指纹在收证时刻计算：若取证窗口树已变，`fp8` 校验会拒绝（既有「取证后冻结」契约的显式化，不是新约束）。
- e2e 缺省 env：仅唯一 `*.env` 自动取，多环境必须显式；否则可能命中错误环境。
- 同步 `rc` 去聚合会改变既有失败路径的 reason 文本，需同步更新回归断言。
