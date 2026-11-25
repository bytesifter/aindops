# Design

## Context

动机见 `proposal.md` 的「Why」。本节只记设计所依据的当前状态与硬约束。

**观测事实（只读勘察，行号对应本树）**：

- 契约测试的沙箱基座在文件顶部建立并有清理义务：`deploy/tests/entry-contract.test.sh:56-60`（`WORK="$(mktemp -d)"`、`SANDBOX="${WORK}/ev-root"`、`export EV_ROOT="${SANDBOX}" EV_LATEST=latest`）、`:65-76`（`trap cleanup EXIT`；`:69` 按 `contract-*` 分支守卫删沙箱）。
- 合成分支来自 `deploy/tests/entry-contract.test.sh:46`（`BRANCH="${DEPLOY_TEST_BRANCH:-contract-$(date +%s)}"`），本仓无同名迭代目录，故该分支形态下无显式双段即无法取证（拒跑）。
- 目标机链入口处存在一次主 shell 破坏性修改：`deploy/tests/entry-contract.test.sh:1094`（`if command -v kubectl`）、`:1096-1098`（注释 + `unset EV_ROOT EV_LATEST`）。bash 的 `if` 不产生子 shell，该 `unset` 作用于全脚本余下部分。
- 同文件已有正例，且纪律已被写明：`deploy/tests/entry-contract.test.sh:878-887`（(6n)）注释「`env -u` 仅对该子进程摘除沙箱钉目录；[禁止] 主 shell unset——会拆掉其后离线用例的沙箱基座」，`:884` 为该形态的实例。
- 组 (17) 位于目标机链块**之后**：`deploy/tests/entry-contract.test.sh:1283-1320`；其调用面 `run_test_async17`（`:1291-1294`）与同步用例（`:1316-1320`）均只经 `PATH`/`ANDOPS_HOME`/`env "$@"` 传参，不含 `EV_ROOT` / `EV_LATEST`。
- 入口拒跑链路：`deploy/deploy.sh:342-368` 的 `evidence_root` 先看双段显式（`:347-350` 短路返回），再 `iter_dir`（`:275-340`、`:351`），合成分支未命中迭代目录且非 master 时打拒跑文案（`:364`）并返回 1；`verb_test` 随之 `die`（`:1169-1173`，文案含「迭代目录解析失败」）。
- 被测实现本身已就位，无需改动：`deploy/deploy.sh:780-793`（`job_probe_state` 只读探测四态）、`:808-819`（三分支 die 文案含「非终态」/「终态」/「探测失败」「处置」）、`:822`（apply 落点）、`:914-939`（`job_run` = 同步形态，`:920` 先删同名 Job 再 `:921` 调 `job_submit`）。
- 目标机链四条受 `unset` 影响的入口调用：`:1137`（(6) e2e）、`:1154`（(6d-a) static）、`:1164`（(6d-b) static）、`:1177`（(6i) e2e）。
- 调用方证据面隔离已关闭并带守卫：`deploy/deploy.sh:1385-1392`（e2e 末步 `env -u EV_ROOT -u EV_LATEST bash .../entry-contract.test.sh`），守卫（15-b）在 `deploy/tests/entry-contract.test.sh:1233-1236`。
- 汇总与判红出口：`deploy/tests/entry-contract.test.sh:1322-1324`（`printf 'entry-contract.test: pass=%d fail=%d skip=%d'` + `[ "$fail" -eq 0 ]`）。
- 证据两次实测：`dev-notes/governance/20261121-104500/evidence/e2e/summary.json`（`status=fail`、`reason=演练步失败：entry-contract`、指纹 `21f63c38…`）与 `dev-notes/governance/20261123-213046/evidence/e2e/summary.json`（同值、指纹 `3a0a1db…`）。
- 环境相关事实：本机（Windows 宿主）无 `bash`（WSL 未安装）——`bash --version` 与两次 `bash -c` 探测均失败（[未验证] 项因此无法本地预演）；`deploy/` 与 `origin/master` 无差异（`git diff --stat origin/master...HEAD -- deploy/` 为空），缺陷在本树与主干同形。

**硬约束（外部，不在本仓内改）**：

- `./norms/AGENTS-test.md` §3.2（`:125`）：非迭代执行单元（含契约沙箱）的证据面 = 显式 `EV_ROOT` 指定的临时面，不入库、不常驻、轮次即弃，[禁止] 向 `dev-notes/` 持久落证据。
- `./skills/and-feature-admit/references/integration-standards.md` §8.3（`:120`）：一轮一个证据目录，全部入口调用经同一显式 `EV_ROOT` / `EV_LATEST`，[禁止] 逐层各自解析证据根。
- `./skills/and-feature-qualify/references/verify-standards.md`（`:131`）：迭代目录未命中时入口拒跑并报缺，两条合法路径为「建迭代目录 / 显式 `EV_ROOT` 沙箱」。
- 同树并行另一个 change（F-162，`fix-entry-contract-dup-assertions`）会触碰组 (17) 的断言期望侧，故本 change 的改动面 [必须] 可与其逐行合并。

## Goals / Non-Goals

**Goals:**

- 让组 (17) 在目标机上真正跑到被测分支（同名 Job 拒复用三分支 + 同步路径），而不是在入口解析阶段被拒跑。
- 让该组任何「非零退出」断言都不能被「拒跑」满足——即把假绿判据机械化，且该判据自身在缺陷树上可判红。
- 使沙箱基座的生命周期不再由执行位置决定（目标机链是否运行、组顺序如何变化都不影响离线组的证据面）。
- 与 F-162 的改动能逐行共存（只做加法与调用面环境改动）。

**Non-Goals:**

- [禁止] 改入口 `deploy/deploy.sh` 的任何语义（拒跑、双段优先、探测三分支都保持现状）；拒跑本身是正确的 fail-closed。
- [禁止] 改组 (17) 既有 11 条断言的比较对象、期望值与文案集合（属 F-162 的断言对拍工作面）。
- [禁止] 改 F-46 的 e2e 契约步 `env -u` 形态与其源码守卫 (15-b)。
- [禁止] 为本 change 新增持久证据或目录（一次性域纪律见 `./norms/AGENTS-test.md` §3.2 `:125`）。
- 不裁决「同步路径先删后提是否应拒复用」这一语义问题——该问题归 F-162 的 change，已裁决为「修断言、不修实现」（见 `openspec/changes/fix-entry-contract-dup-assertions/design.md` Q1），本 change [禁止] 在本条改动任一侧。

## Decisions

### P1 根因纠正：把主 shell `unset` 换成逐调用的 `env -u`

**提议方案**：删除 `deploy/tests/entry-contract.test.sh:1098` 的主 shell `unset`，改为在受影响四条目标机链调用（`:1137`、`:1154`、`:1164`、`:1177`）的调用前缀加 `env -u EV_ROOT -u EV_LATEST`。沙箱基座 `:60` 的 `export` 因此在全脚本生命周期有效。

**理由**：目标机链要测的正是「入口默认解析 / 回落语义」，离线组要的是「显式沙箱」。两者共用同一 shell，主 shell 的破坏性 `unset` 把共享状态改成了单一用途，违反同文件 `:882-883` 已写明的纪律。逐调用 `env -u` 让「弄脏共享状态」变成「哪条子进程需要默认语义就摘哪条」，与 (6n) 的既有正例同构。

**备选与否决**：

- 备选 A：保留 `:1098`，仅在组 (17) 前重新 `export`。可行但保留根因与位置依赖（未来新增离线组、或调整组序仍会被断供）；作为纵深保留（见 P2），不单用。
- 备选 B：在 `:1098` 之后重新 `export` 复原基座。属「先破坏后恢复」，中间段落仍处失供窗口，且逻辑上比 P1 多一段状态转移；不采用。
- 备选 C：改入口 `evidence_root`，让「空双段 + 无迭代目录」不再拒跑。[禁止]：会废掉 fail-closed 语义，且直接反掉已落地的（14-d）/（14-f）判据（`deploy/tests/entry-contract.test.sh:1214-1222`）。
- 备选 D：给测试脚本造一个真实迭代目录。会向 `dev-notes/` 落一次性目录，违反 `./norms/AGENTS-test.md` §3.2 `:125` 与 (6d) 已有的临时目录处置纪律；不采用。

### P2 纵深：组 (17) 显式钉入双段

**提议方案**：`run_test_async17`（`:1291-1294`）与 (17-e) 的同步调用（`:1316-1320`）经 `env EV_ROOT="${SANDBOX}" EV_LATEST=latest` 显式钉入；不依赖顶部 `export` 与组在文件中的位置。

**理由**：该组是「同名 Job 拒复用」契约的入口侧自证面，证据面来源 [必须] 是该组自身的离线沙箱声明（`./norms/AGENTS-test.md` §3.2 非迭代执行单元 = 显式 `EV_ROOT` 临时面）。显式钉入使该组位置无关：即使 P1 未落地、或未来再插入主 shell 状态改动，组 (17) 仍自持证据面。

**与 F-46 的叠加关系**：`deploy/deploy.sh:1390` 的 `env -u` 摘除的是**调用方**证据面（T2 本轮 `EV_ROOT=<档案袋>/evidence`、`EV_LATEST=.`），组 (17) 钉入的是**测试自身**沙箱。净效果 = 调用方零继承 + 测试自持沙箱，两者不冲突，且 [必须] 保持双段（`EV_LATEST` 缺段会落到 (14-d) 的「半显式不构成沙箱声明」分支）。

### P3 假绿判据的形态

**观测事实**：拒跑必然在 stderr 留下闭集文案——先由 `evidence_root` 打 `缺迭代目录`（`deploy/deploy.sh:364`，返回 1），再由 `verb_test` 的 `die` 打 `迭代目录解析失败`（`:1173`）。因此「rc≠0 且 stderr 不含该闭集」才是「真正的拒复用」，这一对条件可机械化。

**提议方案**（全部为**新增**断言，不改既有 11 条；合计 7 条）：

1. 组入口沙箱自证：`EV_ROOT` 与 `EV_LATEST` 均非空（1 条）。
2. 互斥断言：组 (17) 每条「非零退出」场景（(17-a)/(17-b)/(17-d)/(17-e)）配对一条「stderr 不含拒跑文案闭集」断言（4 条）；正例 (17-c) 另配一条「stderr 不含拒跑文案」（1 条）。
3. 顺序纪律：互斥断言 [必须] 紧跟各自场景调用、在 `reset_lib` 与下一次调用之前（`N17_ERR` 是每个场景覆写的同一文件，`:1290`）。
4. 回潮检测（附条，[推荐] 落地）：源码形态守卫 1 条——`${BASH_SOURCE[0]}` 内不得存在主 shell 形态的 `unset EV_ROOT EV_LATEST`（1 条）。合计 7 条新增断言，据此破树预期 `pass=230 fail=14`、修复后 `pass=244 fail=0`（237 条基线）。

**备选与否决**：

- 备选 1：把互斥条件并入既有 rc 断言（一条断言同时判 rc 与非文案）。会改既有断言语义与判红粒度，与 F-162 的对拍工作面重叠；不采用（边界）。
- 备选 2：只加组入口自证。只能证明变量非空，不能证明入口确实走完了 `evidence_root` 解析（变量在位仍可能因其它原因 die）；覆盖不足。
- 备选 3：纯源码形态守卫（grep 断言「主 shell 无 `unset EV_ROOT EV_LATEST`」）。快照式守卫证明不了运行时行为，只能作附条；[推荐] 与 P1 一起落地，作回潮检测，不替代行为断言。
- 备选 4：仅靠 (17-c) 正例作为控制。可行但顺序脆弱（正例若被提前拒跑，其余断言的假绿仍需另行识别）；本方案保留正例控制，作为**额外**一条互斥断言而非唯一判据。

### P4 红/绿判别（TDD 义务）

守卫 [必须] 先在缺陷树上判红：未修且 kubectl 可用（见 P6）时 `EV_ROOT` 为空 → 自证断言红；各场景 stderr 含 `缺迭代目录` → 5 条互斥断言全红；主 shell `unset` 仍在 → 形态守卫红（合计 7 条全红）。修复后全绿。若守卫在缺陷树上不能红，则该守卫不成立（这条自证是本 change 对「假绿」缺陷类的唯一可复核凭据）。

### P5 证据面与本次执行留档

契约套件执行属**非迭代执行单元**的一次性执行，其沙箱由 `:65-76` 的 `trap` 清理，不产生持久证据。本 change 的正式留档走迭代内入口演练：在迭代树内跑入口 `test --layer e2e`，证据由入口写到 `dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/latest/e2e/`（形态见 `./norms/AGENTS-test.md` §3.2 `:116-123`），其 `status` 与 `reason` 即本 change 的验收读面。

### P6 复跑环境的选择

**观测事实**：缺陷带环境条件——`:1094` 的 `if command -v kubectl` 为假时，`:1098` 的 `unset` 根本不执行，沙箱基座存活，组 (17) 反而绿。因此**无 kubectl 的环境既不能复现缺陷、也不能作为修复验收**。

**提议方案**：验收复跑 [必须] 在 kubectl 可用、且 `deploy/envs/test.env` 对应的目标机上、在迭代工作树内执行；报告 [必须] 记录环境事实（kubectl 可用、执行树、指纹）。本机（Windows 宿主，无 `bash`、无 kubectl）只做静态复核。

## Risks / Trade-offs

- [风险] P1 的逐调用改动漏掉一处 → 该用例仍继承沙箱、证据落到 `SANDBOX`，其「迭代内落点 / 根路径不落证据」类断言红。→ 缓解：四条调用逐条核对；且这些断言本身就是落点守卫（若证据误落 `SANDBOX`，`(6d-a)` / `(6i)` 的落点断言即红，不会静默通过）。
- [风险] 在无 kubectl 的机器跑套件全绿，却未验证缺陷路径（环境条件造成的第二种假绿）。→ 缓解：P6 的环境事实入报告；验收读面 [必须] 来自目标机。
- [风险] 与 F-162 同树并行改同一段（组 (17) + 调用面）。→ 缓解：本 change 只做加法（新增 7 条断言）与调用环境前缀；F-162 侧改期望值时按行合并，冲突交人裁，[禁止] 自动取舍。
- [风险] 断言数增加使契约套件用例数从 11 变 18、整包 237 变 244，若报告未记会造成「覆盖被稀释 / 变厚」不可复核。→ 缓解：`report.md` 按 `./norms/AGENTS-test.md` §3.2 `:141` 记用例数变化。
- [权衡] 互斥断言与既有文案断言存在判红重叠（同一场景可能同时红两条）。接受：判红粒度换来了「假绿不可静默」，且互斥条件与文案断言指向不同缺陷类（环境失供 vs 文案漂移）。
- [权衡] 逐调用 `env -u` 使目标机链每条调用多一层包装，可读性略降。接受：与 (6n) 既有形态一致，且注释已先给出纪律。

## Open Questions 与已裁决记录

1. **同步路径语义漂移**：`deploy/deploy.sh:920-921` 在 `job_submit` 前先 `kubectl delete job`，使同步路径在真实集群上对同名的活 Job 实际是「先删再提」，而不是 (17-e) 期望的「拒复用」。桩面之所以能绿，是因为假 kubectl 的 `delete job` 不改变 `get job` 的 `.status.active` 应答（`deploy/tests/entry-contract.test.sh:258-262` 与 `:139-149`）。该问题属 F-162 的「断言期望 vs 入口实现」对拍面，本 change 不裁决、[禁止] 在本 change 内改任一侧。
2. **台账行号陈旧**：F-131 行把拒跑文案定位为 `deploy/deploy.sh:349` / `:1139`，实测当前树与 `origin/master` 均为 `:364` / `:1173`（`deploy/` 两树无差异）。是否回写台账由主控裁决；本 change 不改台账。
3. **修复范围（已裁决 2026-11-24：采纳 P1 + P2）**：P1 = 把 `deploy/tests/entry-contract.test.sh:1098` 的主 shell `unset EV_ROOT EV_LATEST` 换成四条 test 调用（`:1137` / `:1154` / `:1164` / `:1177`）的逐调用 `env -u`（根因纠正，与 (6n) 正例同构）；P2 = 组 (17) 自身双段显式钉入（纵深：未来即便再插入主 shell 状态改动，该组仍自持证据面）。裁决依据：`EV_ROOT` / `EV_LATEST` 只被 `evidence_root()`（`:342`）、e2e / static 证据寻址（`:406` / `:408` / `:490`）、`sweep_orphans`（`:954`）与 `test` / `collect` 的证据寻址（`:1172-1175` / `:1199-1201`）消费，而 `build` / `up` / `check` / `recycle` 均不读——故四条调用包装不改变 block 内其余 8 处调用语义。只做 P2 会保留「主 shell 拆基座」这一缺陷类，不采用。
4. **F-131 单独达成 `fail=0` 是否成立**：源码推断（[未验证]，本机无 bash 无法运行）钉入后 (17-a..e) 11 条应全绿；若目标机复跑仍有红，残余差 [必须] 交 F-162 承接，不在本 change 扩大改动面。

## Migration Plan

无部署与回滚需求：改动仅限测试脚本与一处文档描述，不涉及入口语义、声明面或集群对象。回滚 = 还原 `deploy/tests/entry-contract.test.sh` 与 `deploy/README.md` 的对应行；无需清理集群或证据面。
