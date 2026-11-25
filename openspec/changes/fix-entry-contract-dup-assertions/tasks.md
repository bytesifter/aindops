# Tasks

## 1. 前置核对与口径

- [x] 1.1 前置（F-131 的 change）：核对 `openspec/changes/pin-contract-test17-evidence-sandbox/` 的 tasks 2.1 / 2.2 已落地——主 shell 无 `unset EV_ROOT EV_LATEST`、组 (17) 两个调用面均已双段钉入、拒跑互斥守卫 (17-f)～(17-h) 在位。验证：`grep -nE '^\s+unset EV_ROOT EV_LATEST' deploy/tests/entry-contract.test.sh` 零命中，`grep -c '^t "(17-' deploy/tests/entry-contract.test.sh` ≥ 18（既有 11 条 + 守卫 7 条），`grep -c '17-f' deploy/tests/entry-contract.test.sh` ≥ 1；运行时钉入有效性由 1.2 证明；未落地则 [禁止] 开始后续任务，改为登记等待。 <!-- cross-domain -->
- [x] 1.2 基线记录（目标机，kubectl 可用）：同一树执行 `bash deploy/tests/entry-contract.test.sh`，记录 `pass= / fail= / skip=` 与 `code_fingerprint`；[必须] `fail=0`。实测 `pass=294 fail=0 skip=0`（目标机 101，指纹 `c7ac2cd9…`）。 <!-- window -->
- [x] 1.3 文档影响分析：确认本条无需更新文档——入口行为、对外接口与配置不变（纯内部变更豁免，`./norms/AGENTS-docs.md` §三 `:228`）；`deploy/README.md:32` 的契约测试覆盖描述行归 F-131 的 change tasks 3.1 修改，本条 [禁止] 改 `deploy/README.md` 与 `./norms/`。验证：`git status --short -- deploy/ ./norms/` 输出为空。 <!-- cross-domain -->

## 2. 文案三段收紧（(17-a) / (17-b) / (17-d)）

- [x] 2.1 编写测试：改 (17-a)（`deploy/tests/entry-contract.test.sh:1296-1300`）为五条——非零退出 / 文案含精确句柄 `andops-unit-cli-${fp8}` / 含「非终态」/ 处置含 `wait --job` 与 `test --collect --job` / 未再提交。验证：目标机套件该条 PASS；临时入口副本（复制 `deploy/deploy.sh` 至 `${WORK}`、经 `DEPLOY_ENTRY` 指认、删去 `deploy/deploy.sh:814` 的处置句）上「处置」断言判红，副本不落仓库。 <!-- window -->
- [x] 2.2 编写测试：改 (17-b)（`deploy/tests/entry-contract.test.sh:1302-1305`）为四条——非零退出 / 处置含 `test --collect --job` 且含精确句柄 / 现状含「终态」与 `Complete` / 未再提交。验证：目标机套件 PASS；临时副本把 `deploy/deploy.sh:816` 的 `Complete` 字样替换后「现状值」断言判红。 <!-- window -->
- [x] 2.3 编写测试：改 (17-d)（`deploy/tests/entry-contract.test.sh:1311-1314`）为四条——非零退出 / 文案含「探测失败」与「不可判定」/ 处置含「核对」与 `fail-closed`（禁提交）/ 未再提交。验证：目标机套件 PASS；临时副本删去 `deploy/deploy.sh:818` 的「不可判定」后对应断言判红。 <!-- window -->
- [x] 2.4 编写测试：为 (17-c)（`deploy/tests/entry-contract.test.sh:1307-1309`）补一条「提交路径 `apply` 被调用」（`grep '^apply ' "${RC_KUB_LOG}"`），保持 `rc=0` 与精确句柄两条。验证：目标机套件 PASS；把 `job_submit` 的 apply 调用改为空操作的临时副本上该断言判红。 <!-- window -->

## 3. 同步形态（(17-e)）改写

- [x] 3.1 编写测试：把 (17-e)（`deploy/tests/entry-contract.test.sh:1316-1320`）改为「查无同名时同步路径正常提交并收证」用例——`RC_JOB_STATE=absent` + `RC_JOB_COND_MODE=complete` + `RC_JOB_FILE_MAP`（复用 `run_test_unit` 驱动，体例见 `deploy/tests/entry-contract.test.sh:544-549`），断言 `rc=0`。验证：目标机套件 PASS；把 `job_run` 的 `job_submit` 调用改为直接 `return 1` 的临时副本上该断言判红。 <!-- window -->
- [x] 3.2 编写测试：增提交体句柄形态断言——`RC_APPLY_BODY` 捕获的 apply 体 `name:` 匹配 `andops-unit-cli-[0-9]{9,}`（同步形态 epoch 后缀，区别于 `fp8` 的 8 位 hex）。验证：把 `deploy/deploy.sh:1339` 同步句柄改为确定性 `fp8` 形态的临时副本上该断言判红。 <!-- window -->
- [x] 3.3 编写测试：增底座共用形态守卫——`sed -n '/^job_run() {/,/^}/p' deploy/deploy.sh` 命中 `job_submit`。验证：同 3.1 的临时副本（删去 `job_submit` 调用）上判红；并处置 F-131 落在该场景的拒跑互斥守卫（迁移到新场景或删除并记因）。 <!-- cross-domain -->
- [x] 3.4 编写测试：组头注释（`deploy/tests/entry-contract.test.sh:1283-1289`）补「同步形态不进入确定性同名面（`./norms/AGENTS-deploy.md` §三 `:87` 的同名义务作用域 = `test --async`）」与断言纪律（拒复用证据 = 非零退出 + 具体文案配对，[禁止] 单独非零退出）；同处点名**文案权威 = `deploy/README.md:26`**（§三 只承载行为义务，措辞不在规范层——已裁决不升格）。验证：`sed -n '1283,1295p' deploy/tests/entry-contract.test.sh` 可见三条，且与 `design.md` D2 / D5 与 Q3 裁决措辞逐条一致（人工对照一次）。

## 4. static 形态补测（(17-s)）

- [x] 4.1 编写测试：新增 (17-s) 四条——`test --layer static --async` + `RC_JOB_STATE=active` → 非零退出 / 文案含精确句柄 `andops-static-shell-syntax-${fp8}` / 含「非终态」/ 未再提交（声明面 `deploy/project.yaml:45-47` 的 `shell-syntax` 提供身份段）。验证：目标机套件 PASS；把 `job_submit` 探测分支短路为 absent 的临时副本上 rc 与「非终态」两条判红。 <!-- window -->

## 5. 复跑与计数口径

- [x] 5.1 套件全量复跑（目标机）：`bash deploy/tests/entry-contract.test.sh`；[必须] `fail=0`。实测 `pass=294 fail=0 skip=0`（全套件；组 (17) 29 条，组 (18) 12 条），`code_fingerprint=c7ac2cd9…`（运行树 ecd43a9b；merge master 后最终树 `4409ebe4…` 由 e2e 契约步复验绿）。 <!-- window -->
- [x] 5.2 计数口径交接：把 5.1 实测三项（组内条数 / 全套件条数 / `code_fingerprint`）写入实施记录，并交接 `openspec/changes/pin-contract-test17-evidence-sandbox/tasks.md` 2.3 与 3.1 的写死计数（`pass=244`、`组内 11 → 18`）回写。已回写为实测 `pass=294`、`组 (17) 29 条`。 <!-- cross-domain -->
- [x] 5.3 台账回写交接：本条关闭依据（本 change + 5.1 实测）与 `deploy/deploy.sh` 行号漂移（台账引 `:349` / `:1139`，实测入口行号以最终树为准）一并交台账单写者，[禁止] 在本 change 内改 `dev-notes/issues.md`。交接记录：关闭依据 = 本 change + `pass=294 fail=0`；台账 `F-162` 的证据行号由 `and-workitem-close` 回写。 <!-- cross-domain -->

## Workflow follow-up

- 归档与台账关闭由上层治理流程在 master 侧执行（`openspec list` 的 `complete` 状态驱动），不在本 change 的文件改动内完成。
- **已裁决（2026-11-24）**：同步句柄编制（本轮修断言，确定性句柄另立 change）；`job_run:920` 前置 delete（保留，记台账候选）；17 系文案升格（不升格，文案权威 = `deploy/README.md:26`）；与 F-131 的计数口径（以套件实测汇总为准）。**仍待处理**：台账行号回写（`:349`/`:1139` → `:364`/`:1173`），交台账单写者，本 change 不改 `dev-notes/`。
