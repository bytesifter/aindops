# Proposal: fix-entry-test-contract

## Why

`deploy/deploy.sh` 入口存在三个契约缺陷（本轮 qualify 全链预检发现，均有定位证据）：① e2e 证据落点错位——`evidence_emit` 对所有层硬编码 `<层>/<app>/`，e2e 产物落 `latest/e2e/andops/`，而 G3 门禁只认 `latest/e2e/summary.json`（`worktree_merge_check.py` L140-143），**入口产出喂不进自家门禁**，master 的 add-deploy-domain 轮已因此被人判放行一次；② unit 载体覆盖收窄——Job 只跑 `pytest skills/_shared/tests`，article 套件（26 用例）与 CLI 套件（100 用例）掉出链路，而 `check` 就绪判定却检查 `RUNNER_NODE_IMAGE`（全文件无一处消费它——node 镜像被供给、被检查、从不使用，接线遗漏实锤）；③ 入口契约测试孤儿——`deploy/tests/entry-contract.test.sh` 不在 systest glob（`skills/*/tests/*.test.sh`）内，从未入链执行。为什么现在：本轮 qualify 正在跑全链验证，修复随本轮出证据直接自证；缺陷 1 若不修，本轮 G3 证据又需收集侧 workaround。

## What Changes

- **e2e 证据布局归位**：`evidence_emit` 按层特判落点——e2e 落 `latest/e2e/`（无 app 段），对齐 `norms/AGENTS-test.md` §3.2 契约与 G3 门禁解析；unit/systest 维持 `latest/<层>/<app>/`
- **unit 载体覆盖恢复（双 Job）**：python Job 扩为多目标 pytest（`skills/_shared/tests` + `skills/and-article-validate/tests`，单 junit，零计数逻辑改动）；新增 node Job（runner-node 镜像）跑 CLI——`npm ci` pre-flight + `npm run build` + `node --test --test-reporter=junit`（node 26 原生 junit reporter，package.json 零改动），证据落 `latest/unit/cli/`
- **入口判定语义补全**：`job_run` 参数化镜像与脚本、`evidence_emit` 参数化 app；CLI Job 的 `npm ci` 失败约定 `rc=2` → 证据记 `not_executed` + 原因（依赖安装是被测前置，非被测行为失败），[禁止] 回退本地执行
- **契约测试入链 + 瘦身**：`entry-contract.test.sh` 删 (4) unit 重执行块（与真实 unit 层证据重复），保 (6) e2e 全动词演练（重估后全为秒级快动词）并将其断言归位为 `latest/e2e/summary.json`——兼作缺陷 ① 的永久回归守卫；挂载点修正（实施期发现）：systest glob **不扩**——runner 容器（python/node slim 基座）无 kubectl，shell 契约测试在容器内必败，改为 e2e 演练末步**宿主侧**执行并以 `AM_CONTRACT_GUARD=1` 防递归；cleanup 扩删自身证据沙箱（`dev-notes/test-reports/contract-<ts>/`）
- **CLI 存量缺陷修复（人判扩面）**：CLI 套件首次入链暴露存量缺陷——update 流程「写登记前可写预检」被读登记倒挂（HOME 路径含文件组件 ENOTDIR 时先炸「读取安装登记表失败」，`preflightRegistry` 的「目录不可写」诊断永远轮不到，`cli/test/cli.test.mjs:616` 用例锁定期望）。修复 = `cli/src/commands.ts` 三处同源调用点对调（init / update 单项 / update --all：preflight 提到 readRegistry 之前），人判拍板扩面（探索/规划时声明「不改 cli/」，qualify 运行时证据触发修订）
- **文档同步**：`deploy/README.md` 载体段补记（unit 双 runner、CLI rc=2 前置语义、e2e 宿主侧契约校验）

## Capabilities

### New Capabilities

（无——本仓不设 specs，见 AGENTS.md §六.9）

### Modified Capabilities

（无——spec 机制已由 remove-specs 退役；本 change 为纯实现修复与测试接线，`.openspec.yaml` 已声明 `skip_specs: true`）

## Impact

- **代码**：`deploy/deploy.sh`（M：evidence_emit 路径特判 + job_run/evidence_emit 参数化 + 容器脚本常量与助手 + verb_test per-app 循环（rc=2 判定）+ e2e 末步宿主侧契约调用 + junit 求和双口径兼容（node reporter 无 testsuite 层，qualify 运行时修复）+ ENTRY_PATH 绝对化（e2e 演练子调用发生在 cd REPO_ROOT 之后，qualify 运行时修复））；`deploy/tests/entry-contract.test.sh`（M：删 (4)、(6) 断言归位 + GUARD、cleanup 证据沙箱、头部场景注释同步）；`deploy/README.md`（M：载体段三条）；`cli/src/commands.ts`（M：三处 preflight/readRegistry 倒挂对调，人判扩面）
- **证据布局（消费方契约内变化）**：unit 由单 app 变双 app（`latest/unit/andops/` + `latest/unit/cli/`）、e2e 去 app 段——G3 门禁（`worktree_merge_check.py`）与 qualify/admit 消费方按 `AGENTS-test.md` §3.2 契约本就如此解析，无需改动
- **不改**：norms/、skills/、config.yaml；package.json；G3 门禁脚本（cli/ 原声明不改，qualify 运行时人判扩面修复存量缺陷——见 What Changes 第 5 条与 design 决策 7）
- **流程**：档位 2（任务行含实现）→ 需测试计划与分层证据；并入本分支（feature/remove-specs）本轮 qualify 的计划 v1.1 与全链验证，不单独立轮

**最后更新**：2026-10-25
**版本**：1.0
