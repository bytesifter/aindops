# Proposal

## Why

观测事实（本树 2026-11-24 实读；行号均取本树 HEAD `8bba241c`）：

- master 集成验证（T2）e2e 整包 fail：`dev-notes/governance/20261123-213046/evidence/e2e/summary.json:4`（`status=fail`）、`:5`（`code_fingerprint=3a0a1db3…`）、`:16`（`reason=演练步失败：entry-contract`）；T2 隔离树 `a2d9c6b5`。台账 F-162 记录本轮目标机实测 `pass=230 fail=7`（2026-11-23T22:05+08:00，目标机 101；`dev-notes/issues.md:101`）。
- 7 红与 F-131 记录（`dev-notes/issues.md:78`，2026-11-21 轮，指纹 `21f63c38…`）列出的 7 条逐条同构。
- 机制链（可复核）：契约脚本把证据面钉入一次性沙箱（`deploy/tests/entry-contract.test.sh:57-60`）→ 目标机链入口在主 shell `unset EV_ROOT EV_LATEST`（`:1096-1098`）→ 组 (17)（`:1283-1321`）在其后运行且未重钉双段 → 入口 `evidence_root` 对合成分支 `contract-<epoch>`（`:46`）既无迭代目录、又无双段显式 → 按「回落收容已退役」fail-closed 拒跑（`deploy/deploy.sh:342-368`，报缺文案 `:364`）→ `verb_test` `die`（`deploy/deploy.sh:1173`）。
- 组内 11 条断言的分布：7 红 = (17-a) 文案、(17-b) 处置与「终态」、(17-c) 正常提交与句柄格式、(17-d) 文案、(17-e) 同步路径；4 条以拒跑侥幸通过（假绿）= (17-a) 非零退出、(17-a) 未再提交、(17-b) 非零退出、(17-d) 非零退出。
- 两树同源：T2 树 `a2d9c6b5` 的契约脚本与本树 blob 相同（`62f706445b0a658204f1e39c0247236c89e3f849`）；`deploy/deploy.sh` 两树差异仅在 `iter_dir` 的声明制增补（`:276-337`），17 系探测与文案零差异 → 7 红不可归因于入口实现漂移。
- 归因限制：当轮 stderr 未入证据（档案仅存 `summary.json` 计数），逐条归因以「机制链 + 计数逐条吻合 F-131 记录」为据，标「未验证（原件未保留）」。
- 环境限制（本机不可复现）：无 Linux bash（WSL 未装发行版）、无 kubectl；`kubectl` 是否存在正是 `:1094` 分支的开关 → 本机不进入 `unset` 段而全绿、目标机进入而红。

本条要解决的第二个失败面（与「沙箱缺失」不重叠，7 红事件暴露）：

- (17-e) 的期望在真集群不可达：同步形态句柄带 epoch 后缀（`deploy/deploy.sh:1339`；静态同步 `:1468`），同名不可能发生；`job_run` 在提交前先 `kubectl delete job`（`deploy/deploy.sh:920`），真集群下探测必读 absent；桩面（`deploy/tests/entry-contract.test.sh:258-262`、`:139-149`）的 `delete job` 不改变 `.status.active` 应答、探测档对任意名应答 → 该断言只在桩里绿，测不到「同名」。
- (17-a)/(17-b)/(17-d) 的文案断言只取关键词子集（`andops-unit-cli-` 前缀、`test --collect --job`、`探测失败`），未编码契约三段（本句柄精确值 / 现状判定依据 / 处置命令及其句柄）。
- 组 (17) 只覆盖 unit 异步形态；static 形态（句柄 `andops-static-<检查名>-<fp8>`，`./norms/AGENTS-deploy.md` §三 `:87`）无 17 系断言。

为什么现在做：迭代 `2026.11.24-entry-contract-convergence` 把「T2 契约断言」列为本批三收敛对象之一（`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:3`），F-131 与 F-162 同批派发并同树承载（`:5`、`:10`）。两条 change 若不在此刻钉死边界，会改同一批断言行（同一失败集）→ 重复实现与同树冲突。

## What Changes

提议方案（全部落在 `deploy/tests/entry-contract.test.sh` 的组 (17) 及其组头注释）：

- (17-e) 改为可判定形态：删除不可达的「同步路径同名非终态拒复用」期望，替换为三条——① 查无同名时同步路径正常提交并收证（`rc=0`）；② 提交体 Job 名带 epoch 后缀（`andops-unit-cli-<≥9 位十进制>`），显式声明同步形态不进入确定性 fp8 同名面；③ 形态守卫：`job_run` 经 `job_submit` 提交（底座共用的结构证据）。
- (17-a)/(17-b)/(17-d) 文案断言收紧为三段：本句柄精确值 + 现状判定依据（非终态 / 终态 `Complete|Failed` / 不可判定）+ 处置命令（含句柄的具体命令）；三条分支各补「未再提交」断言。
- (17-c) 补一条「提交路径 `apply` 被调用」（查无同名必须真提交，不只 `rc=0`）。
- 新增 static 形态用例 (17-s)：`test --layer static --async` 同名非终态 → 非零退出 + 精确 static 句柄 + 文案三段 + 未再提交（判据 `./norms/AGENTS-deploy.md` §三 `:87` 的 static 身份段 = 检查名；声明面见 `deploy/project.yaml:46`）。
- 组头注释写入断言纪律：拒复用证据 [必须] 由「非零退出 + 具体拒复用文案」配对构成，[禁止] 以单独非零退出作为拒复用证据；「拒跑 vs 拒复用」的 rc 假绿守卫归 F-131 的 change，本条 [禁止] 重复实现。
- 裁决建议（同步路径语义漂移；F-131 的 change 已在 `openspec/changes/pin-contract-test17-evidence-sandbox/tasks.md:21` 交接）：本条修断言组、不修入口实现。判据见 `design.md` D2：`./norms/AGENTS-deploy.md` §三 `:87` 把同名 / 替换义务限定在 `test --async` 条目，同步条目（`:85`）无此义务；归档 change 的非目标明示不改句柄编制（`openspec/changes/archive/2026-11-21-refuse-duplicate-job-handle/design.md:21-26`）；而「同步同名拒复用」需先把同步句柄改为确定性 `fp8`，会打穿 `test --collect` 的句柄解析与证据寻址（`deploy/deploy.sh:1186-1195`），属新契约。
- 前置与边界：本条的断言改写以 F-131 的沙箱钉入落地为前提；本条 [禁止] 改 `EV_ROOT` / `EV_LATEST` 钉入逻辑、[禁止] 改 `deploy/deploy.sh`、[禁止] 改 `deploy/README.md`（动词表归 `document-async-verbs-and-ns-derivation` 的 change，契约测试覆盖描述行归 F-131 的 change）、[禁止] 改 `./norms/`、[禁止] 建 `specs/`。
- 非目标：不修 7 红本体（F-131）；不改同步句柄编制（已裁决另立 change）与 `job_run:920` 的前置 delete（已裁决保留，记台账候选）；不改 T2 流程与 e2e 步骤。

## Capabilities

### New Capabilities

无。本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`（本仓不设 specs，`./AGENTS.md` §六.9）：本 change 只改入口契约断言组的期望与覆盖面，不产生 spec 级行为；入口行为契约的权威是 `./norms/AGENTS-deploy.md` §三 `:85-89` 与 `deploy/README.md:26`。

### Modified Capabilities

无（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 契约测试 | `deploy/tests/entry-contract.test.sh:1283-1321`（组 (17) 全段：既有 11 条断言的改写 + 新增 static 用例 + 组头注释）；17 系核心断言 11 → 23（F-131 的守卫 7 条另计；提议，实施时以实测为准） |
| 入口实现 | 不改（`deploy/deploy.sh:780-794` 的 `job_probe_state` 与 `:808-819` 的三分支文案已满足契约；17-e 的不可达属断言侧问题） |
| 规范 | 不改 `./norms/`（§三 `:87` 为原则权威；三分支判据与文案三段义务的细化在 `deploy/README.md:26` 与归档 change 的 design D2-D4） |
| 下游证据 | T2 e2e 的 entry-contract 步（`deploy/deploy.sh:1385-1392`）在本条 + F-131 落地后可作可信机械事实；`dev-notes/governance/20261123-213046/evidence/e2e/summary.json` 的 fail 记录作为缺陷基线保留，不回改 |
| 台账 | `dev-notes/issues.md:101`（F-162 关闭依据 = 本 change + 目标机复跑 fail=0）；`:78`（F-131 边界联动） |
| 同批 change | `openspec/changes/pin-contract-test17-evidence-sandbox/`（前置：沙箱钉入与假绿守卫）；`openspec/changes/document-async-verbs-and-ns-derivation/`（`deploy/README.md` 动词表归其修改） |
| 守卫 | `bash -n deploy/tests/entry-contract.test.sh`（`deploy/project.yaml:46` 的 `shell-syntax` 检查覆盖 `deploy/tests/*.test.sh`）；`openspec validate fix-entry-contract-dup-assertions --strict` |

关联台账：F-162（主症）、F-131（沙箱缺失；本条前置且不重复）、F-46（e2e 契约步证据面隔离义务，本条 [禁止] 回退）、F-60（17 系契约来源，已关闭，`dev-notes/issues.md:150`）。
