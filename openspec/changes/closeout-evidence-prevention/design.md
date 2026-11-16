# Design

## Context

- 入口 `test --layer` 的证据根由 `evidence_root()` 派生三态：迭代分支 → 迭代目录 `test-reports/`；`master` → 收口档案袋 `evidence/`；`EV_ROOT` / `EV_LATEST` 双段显式 → 完全采用环境值（短路，不看分支）。
- 目标机执行时 `REPO_ROOT` = 目标机那棵**分支工作树**，故默认派生 = 证据写进工作树；`test --collect` 只把 `summary.json` / `report.md` 派生到 `latest/`，`runs/` 原始件留在工作树内且不入库。`norms/AGENTS-test.md` §3.2 的留档闭集只约束形状（`junit.xml` / `rc.txt` / `suites.rc` / `summary.json`，[禁止] `*.log`），不约束落点归属。
- 一次性域 = `~/.andops/tmp/<project>/`（`./norms/AGENTS-deploy.md` §五），语义是「用后即清」；证据语义是「入库留存」。两者不是同一类对象——本设计用「运行期落一次性域 → 交付回传入库」两段把它们拆开。
- 门禁寻址面只扫迭代 `test-reports/latest/**`（`./norms/AGENTS-test.md` §3.2），因此**入库证据根不能改**：改的是「运行期中间态落在哪」，不是「证据根在哪」。
- 现状不对称：`skills/and-feature-admit/references/integration-standards.md` §九 已有「目标机留档 [必须] 回传入库」一句；`skills/and-feature-qualify/references/verify-standards.md` §六 无对应义务（F-50 的成因）。
- F-46 现象：e2e 演练的入口契约步 `bash deploy/tests/entry-contract.test.sh` 直接继承调用方环境；调用方（admit T2）显式钉了 `EV_ROOT` / `EV_LATEST`，而契约测试按默认落点断言 → 必 fail。
- tidy 的游离物规则（`skills/and-env-tidy/references/governance-standards.md` §四 末条）明确「只入只读清单、[禁止] 处置」，于是同一批对象每轮被重复审计、无人认领（F-54）。

## Goals / Non-Goals

**Goals:**

- 让目标机运行期证据不再落进被测工作树：规则明确落点，消费方以双段显式 `EV_ROOT` / `EV_LATEST` 声明。
- 让证据「有且只有一份入库副本」：`runs/` 原始件回传入迭代 `test-reports/runs/`，并给出可机械验收的判据。
- 让入口契约步不再继承调用方证据面（F-46）。
- 让落点外游离物从「清单」变成「有 owner、有动作、有验收」的条目（F-54）。
- 给出一条成本极低的机械判据，证明前两条在真实迭代里生效。

**Non-Goals:**

- 不实现回收通道（存量工作树 / 分支 / ns / 镜像的回收归 `closeout-reclaim-channel`）。
- 不修改安全地板（`skills/_shared/references/safety-redlines.md`）；tidy 仍不得操作目标机非 git 文件 / 容器。
- 不改入口默认证据根派生（`evidence_root()` 的分支形态派生保持不变）。
- 不迁移、不回填存量证据；不自动删除任何对象。
- 不改 `recycle` / `prune` 判据，不碰 registry / 集群。

## Decisions

**D1 落点：运行期落一次性域，入库证据根不变。**

规则正文入 `norms/AGENTS-test.md` §3.2；落点形态由消费方以 `EV_ROOT` / `EV_LATEST` 双段显式声明（唯一合法沙箱路径，实现指针 `deploy/deploy.sh` 的 `evidence_root()`，标准指针 `skills/and-feature-admit/references/integration-standards.md` §九）。

- 为什么改规范而不改入口默认：入口无法区分「执行机」与「目标机」，也无法区分「运行期中间态」与「交付证据」；改默认会把门禁寻址面（迭代 `test-reports/latest/**`）一起搬走，直接打断 G3。
- 备选（否决）：入口对目标机调用自动改道一次性域——需要入口知道执行机身份，且会造成「同一轮证据两处」的双写歧义。

**D2 回传：`collect` 之后必须回传 `runs/` 原始件，闭集与 §3.2 一致。**

`verify-standards.md` §六 与 `integration-standards.md` §九 用同一句强度写；交付物 = 迭代 `test-reports/runs/<时间戳>-<指纹前 7 位>/` 与目标机同构。

- 验收判据（机械）：回传后本地迭代目录与目标机对应目录的**文件名集合相等**，且逐件 blob 哈希相等；缺件或多件即未完成。
- 为什么用「文件名集合 + blob」而不是「文件数」：同名不同内容同样是漏传，计数相等会掩盖它。
- 备选（否决）：只回传 `latest/` 的 `summary.json`——`runs/` 是重跑对账与取证复核的唯一原始件，缺它等于把「当时到底跑了什么」交给目标机单副本。

**D3 泄漏：只清契约步的环境，不改 e2e 其它步。**

实现形态 = 契约步以 `env -u EV_ROOT -u EV_LATEST` 执行，与入口契约套件内既有的 `env -u EV_ROOT -u EV_LATEST bash "${ENTRY}" ...` idiom 一致。

- 为什么不整轮清：e2e 自身要用 `EV_ROOT` 写本轮证据；需要干净环境的是**被演练的入口调用**。
- 与回收通道的边界：本改动只作用于 e2e 演练的契约步，不进入 `recycle` / `prune` / `ns` / 镜像 tag 的任何路径，**与 `closeout-reclaim-channel` 无交集**。

**D4 游离物：清单升级为「动作 + 验收 + 下轮复核」，tidy 仍不动手。**

| owner | 动作 | 验收判据 |
|---|---|---|
| 入口 | 入口持有的一次性产物由入口回收；入口未暴露对应动词 → 记「通道未暴露」并按 F-53 归账 | 对象路径不存在，或已迁入声明落点 |
| 人 | 人工产物（脚本 / 安装包 / 临时演练目录）由人清理 | 对象路径不存在 |
| 未归类 | 保守保留 + 入账（复用 F-54 行），[禁止] 猜测物主 | 未清零前每轮列「上轮状态 = 未处理」 |

报告侧 = `governance-report.md` 新增 `### 声明落点之外的游离物（物主清理 · 验收）` 小节，列「对象 / 位置 / 规模 / owner / 动作 / 验收判据 / 上轮状态」。

- 为什么不让 tidy 删：安全地板禁止 skill 操作目标机非 git 文件 / 容器；把「清单」升级为「带 owner 与验收的待办」是能力边界内能做到的最强形态。
- 备选（否决）：tidy 直接 `ssh rm`——越权、不可逆、且无人承担物主确认。

**D5 预防判据：一条命令、一个空集。**

正文：「一轮取证完成后，目标机该分支工作树 `git status --porcelain -uall` [必须] 为空」；qualify 自检入 `verify-standards.md` §六，位置紧随「异步形态的证据终点」（同为 `collect` 之后的动作）。

- 为什么放 §3.2 而不是 `./norms/AGENTS-deploy.md` §五：判据对象是「证据落点」，与 §3.2 同主题；放部署域会让同一主题出现第二权威。
- 为什么用 `-uall`：`--porcelain` 折叠目录会把一整棵未跟踪证据树压成一行，容易被读成「只有一处」。

**D6 单源：路径规则正文只在 §3.2。**

`skills/_shared/references/evidence-contract.md` §四 与 `docs/architecture/contracts/evidence.md` §4 各补一行「目标机运行期 → 一次性域；交付形态见 `norms/AGENTS-test.md` §3.2」，[禁止] 复述。一致性由 `skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 守卫。

## Risks / Trade-offs

- [规则先行的过渡窗：规范已改、历史调用仍写工作树] → 预防判据兜底；存量残留继续由 tidy 列「已合并载体残留」，回收归 `closeout-reclaim-channel`。
- [把一次性域误当证据根，导致门禁扫不到] → 规则显式区分「运行期落点」与「入库证据根」，门禁寻址仍是迭代 `test-reports/latest/**`；回传验收以入库副本为准。
- [回传漏件] → 文件名集合 + blob 双判据；报告列回传清单与失败件。
- [`env -u` 误伤需要环境的步骤] → 只作用于契约步；契约套件全绿 + 新断言兜底。
- [owner 判错导致误清] → 未归类保守保留、人工确认；tidy 不执行删除。
- [同一主题双权威] → D6 只留指针，并由规范一致性检查器与 skill 契约守卫兜底。

## Migration Plan

- 无数据迁移：改动 = 规范正文 + skill 标准 + 报告模板 + 入口一处演练步 + 文档投影。
- 发布 = 随 master 分发；`skills/` → `.dsh/skills` 镜像经 `skills/_shared/local_copy_sync.py` 同步。下游项目在 `and update` 后按新规则设 `EV_ROOT`；承接项记入本迭代 `requirements.md`。
- 回滚 = revert 该提交；入口默认派生未动，回滚后行为回到「证据写工作树」，不产生新的不可逆后果。

文档影响分析（`./norms/AGENTS-docs.md` §三）：命中「契约 / 破坏性变更影响下游项目」→ 本迭代 `requirements.md` 记下游承接项（各项目 `and update` 后按新落点设 `EV_ROOT`）；命中「架构」→ `docs/architecture/contracts/evidence.md` §4 同步。`docs/technical/`、`docs/concepts/`、`docs/user-guide/`、`docs/charter.md`、`README.md` 无命中（无用户可见功能 / 配置项 / 立项材料变化）。

## Open Questions

无。
