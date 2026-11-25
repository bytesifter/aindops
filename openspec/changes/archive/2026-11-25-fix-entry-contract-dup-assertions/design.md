# Design

## Context

现状与约束（动机见 `proposal.md`；行号取本树 HEAD `8bba241c`）：

- 断言面：契约脚本的组 (17) 共 11 条断言（`deploy/tests/entry-contract.test.sh:1283-1321`），位于目标机链分支（`:1094`）之后；该分支在有 `kubectl` 的机器上于主 shell `unset EV_ROOT EV_LATEST`（`:1098`），组 (17) 的可用性因此取决于是否人为重钉双段（F-131 的处置面）。
- 实现面：同名探测与三分支文案在 `job_submit`（`deploy/deploy.sh:780-819`，`job_probe_state` `:780-794`、三分支 `:808-819`）；异步与同步两条路径都经它，但同步路径句柄带 epoch 后缀（`:1339`；静态同步 `:1468`），且 `job_run` 在提交前先 `kubectl delete job`（`:920-921`）→ 同名面在同步路径不可达。
- 桩面（`deploy/tests/entry-contract.test.sh`）：探测档对任意 Job 名返回 `RC_JOB_STATE` 档位（`:139-149`），`delete job` 不改变 `.status.active` 应答（`:258-262`）→ 桩里无法区分「同名拒复用」与「删后重提」。
- 权威面：`./norms/AGENTS-deploy.md` §三 `:87`（async 句柄格式 + 重名必须显式报错失败 + 禁止同名替换）、§三 `:85`（同步 `test` 条目）、`deploy/README.md:26`（三分支处置细化）、归档 change 的 design D2-D4 与 tasks 3.1（文案三段）。
- 计数面：当前全套件 237 条（230 pass + 7 fail）；F-131 落地后预期 244 条（+7 条拒跑互斥守卫）；本条净增 12 条 → 预期 256 条。
- 环境：本机无 Linux bash（WSL 未装发行版）、无 `kubectl`；`kubectl` 是否存在决定 `:1094` 分支是否执行，故本机不能作验收环境。

## Goals / Non-Goals

**Goals:**

- 组 (17) 在 F-131 钉入沙箱后「绿且可复核」：每条断言能区分「拒复用」「拒跑」「没跑到被测分支」。
- 断言期望与 `./norms/AGENTS-deploy.md` §三 `:87`、`deploy/README.md:26`、归档 change 的 design D2-D4 逐条对齐，去掉不可达期望。
- 覆盖 static 形态（句柄 `andops-static-<检查名>-<fp8>`），使 17 系契约在两种身份段都有断言。

**Non-Goals:**

- 不改入口实现（含 `job_run` 的前置 delete 与同步句柄编制）。
- 不改 `EV_ROOT` / `EV_LATEST` 钉入逻辑（F-131 的处置面）。
- 不改 `deploy/README.md`、`./norms/`、组 (17) 之外的断言（(7-e)/(13-i) 的 delete 计数与 (9)/(13) 组不动）。
- 不扩 systest 的 17 系用例：systest 与 unit 同构、共用底座，unit 已覆盖，扩则只增计数无新判据。

## Decisions

### D1 失败面归属：7 红 = 沙箱缺失（F-131），不是入口实现漂移

- 判据：① 机制链可闭合到具体行（`deploy/tests/entry-contract.test.sh:57-60` → `:1096-1098` → `deploy/deploy.sh:342-368` 的 `evidence_root` → 报缺 `deploy/deploy.sh:364` → `die` `deploy/deploy.sh:1173`）；② 组内 11 条 = 7 红 + 4 假绿，逐条与拒跑机制吻合（假绿 = (17-a) 非零退出、(17-a) 未再提交、(17-b) 非零退出、(17-d) 非零退出）；③ T2 树 `a2d9c6b5` 的契约脚本与本树 blob 相同、17 系实现零差异；④ D3 的文案对拍显示三分支文案已满足契约（7 红不含「实现文案与期望冲突」的红）；⑤ F-131 已把该面登记为自己的范围（`openspec/changes/pin-contract-test17-evidence-sandbox/.openspec.yaml:3`、`proposal.md:9-11`）。
- 决策：本条 [禁止] 触碰 `deploy/tests/entry-contract.test.sh:1094-1098` 及其后的证据面钉入逻辑；该面由 F-131 修。
- 替代（否决）：把 7 红当实现漂移改 `deploy/deploy.sh` —— 无实现证据（文案对拍合规），且与 F-131 重复改同一失败集。

### D2 同步路径（(17-e)）：修断言，不修入口实现

- 观测事实：同步句柄 `andops-${layer}-${spec_app}-$(date +%s)`（`:1339`；static `:1468`），同名不可发生；`job_run` 先 `delete job`（`:920`）再 `job_submit`（`:921`），真集群下探测必读 absent；桩 `delete` 无副作用（`deploy/tests/entry-contract.test.sh:258-262`），探测档对任意名应答（`:139-149`）→ 现断言「同步路径同名非终态同款拒复用」（`:1319-1320`）在真集群不可达、在桩里仅侥幸绿。
- 判据（为何不修实现）：① 规范作用域——§三 `:87` 把「重名必须显式报错失败 / 禁止同名替换」写在 `test --async` 条目，同步条目 `:85` 无此义务；② 契约内部不自洽——归档 change 的 D1/D2 想让底座共用自动覆盖同步，但其 Non-Goal 明示不改句柄编制（`openspec/changes/archive/2026-11-21-refuse-duplicate-job-handle/design.md:21-26`），两者叠加使同步同名不可达；③ 成本——要让同步同名可拒，须先把同步句柄改为确定性 `fp8`，会打穿 `test --collect` 的句柄解析与证据寻址（`deploy/deploy.sh:1186-1195`）、与在途 `test --async` 同名冲突、并改变同步重跑语义，属新契约，须另立 change；④ 桩保真度不足以证明真集群语义，先改实现也拿不到可复核断言。
- 决策：(17-e) 改为三条可判定断言——① 查无同名时同步路径正常提交并收证（`rc=0`）；② 提交体 Job 名带 epoch 后缀（`andops-unit-cli-<9 位以上十进制>`，区别于 `fp8` 的 8 位 hex）；③ 形态守卫：`job_run` 体内经 `job_submit`（底座共用）。组头注释显式声明「同步形态不进入确定性同名面」。
- 替代（否决）：A 同步句柄改确定性 `fp8`（成本见判据③）；B 删 `:920` 前置 delete（生产行为无变化，但把 (7-e)/(13-i) 的「2 笔 delete」改成 1 笔、扩到组外断言，且不解决 epoch 句柄 → 断言仍不可达）；C 桩删除保真（把 `delete job` 改为清虚拟状态，可使旧断言变红，但会诱导改实现、并波及 (7) 组状态机，超出断言侧范围）。

### D3 三分支文案对拍与三段化收紧

| 分支 | 入口文案（`deploy/deploy.sh`） | 现有断言（`deploy/tests/entry-contract.test.sh`） | 对拍结论 |
|---|---|---|---|
| 非终态 active | `:814` 含精确句柄、`非终态`、现状依据（`active>0` / 无终态 condition）、处置（`wait --job` → `test --collect --job`、卡死记因 / `recycle --ns`） | `:1296-1300` 文案只 grep `andops-unit-cli-` 前缀 + `非终态`；未再提交有 | 实现合规；断言弱（缺精确句柄与处置） |
| 终态 terminal:Complete | `:816` 含精确句柄、`终态未收证`、`Complete`、处置（`test --collect --job` 收证后即删 / `recycle --ns`） | `:1302-1305` 处置只 grep `test --collect --job`、现状只 grep `终态` | 实现合规；断言弱（未校验句柄、`Complete` 值、未再提交） |
| 查无 absent | `:812` 走现行提交路径，`:822` apply | `:1307-1309` `rc=0` + 句柄精确 | 合规；断言可补「apply 已调用」（本条补） |
| 探测失败 unknown | `:818` 含 `探测失败`、`不可判定`、`处置`、核对连通性、`fail-closed` 禁提交 | `:1311-1314` 文案只 grep `探测失败` + `处置` | 实现合规；断言弱（未校验「不可判定」、禁提交、未再提交） |
| 同步 active | `:1339` epoch 句柄 → `:920` 先 delete → `:810` 探测读 absent | `:1316-1320` 期望同名拒复用 | 断言不可达（见 D2） |

- 决策：断言按「语义段」组合，不逐字比对——三段 = 精确句柄（`andops-unit-cli-${fp8}`）/ 现状判定依据（`非终态`；`终态` + `Complete|Failed`；`不可判定`）/ 处置命令（`wait --job`、`test --collect --job`、`recycle`、核对连通性与禁提交）。三条分支各补「未再提交」（`grep '^apply '` 无命中）。
- 替代（否决）：整条文案逐字断言——措辞微调即红、维护成本高。

### D4 补 static 形态用例

- 判据：§三 `:87` static 身份段 = 检查名（句柄 `andops-static-<检查名>-<fp8>`），且 `job_submit` 为两形态共用底座；声明面 `deploy/project.yaml:45-47` 已声明 `shell-syntax`，用例可直接驱动。
- 决策：新增 (17-s) 4 条：非零退出 / 文案含精确 static 句柄 / 含「非终态」/ 未再提交；驱动 `test --layer static --async` + `RC_JOB_STATE=active`。
- 替代（否决）：仅覆盖 unit —— static 句柄面的探测分支无断言（现状缺口）。

### D5 假绿边界与 F-131 守卫的处置

- 观测事实：4 条假绿（拒跑致通过）属 F-131；其 change 已按 `openspec/changes/pin-contract-test17-evidence-sandbox/tasks.md:5-6` 写 7 条 (17-f)～(17-h) 守卫（沙箱自证 + 拒跑文案互斥）。
- 决策：本条只做「内容配对」——非零退出断言 [必须] 与具体拒复用文案在同一场景配对（本条改写后天然满足）；[禁止] 重复实现「拒跑文案互斥」守卫。
- 迁移：本条改写 (17-e) 后，F-131 落在该场景上的拒跑互斥守卫失去落点 → 实施时 [必须] 迁移到新场景或删除并记因（交接见 `openspec/changes/pin-contract-test17-evidence-sandbox/tasks.md:21`）。
- 替代（否决）：保留 17-e 旧场景以留住守卫 —— 等于保留不可达断言。

### D6 验收口径与判别力

- 不写死条数：验收以套件汇总实测为准，记录「组内条数 / 全套件条数 / `code_fingerprint`」三项环境事实；预期 17 系核心断言 11 → 23（F-131 的守卫 7 条另计）、全套件 244 → 256（净 +12），实施时以实测为准。
- [禁止] 以本机绿作验收依据：本机无 `kubectl`，`:1094` 分支不执行，组 (17) 的可用性条件不成立。
- 判别力：每条新 / 改断言 [必须] 在临时入口副本（复制 `deploy/deploy.sh` 到 `${WORK}`，经 `DEPLOY_ENTRY` 指认并注入对应变异）上判红一次，证明断言非恒真（方法同归档 design D6 的核实方式，`openspec/changes/archive/2026-11-21-refuse-duplicate-job-handle/design.md:62-66`）。

### D7 边界

[禁止] 改 `deploy/deploy.sh`、`EV_ROOT` / `EV_LATEST` 钉入逻辑、`deploy/README.md`、`./norms/`、组 (17) 之外的断言、`dev-notes/`；[禁止] 建 `specs/`。

## Risks / Trade-offs

- [风险] F-131 未落地或顺序颠倒 → 本条改写无法验证、同一行区冲突 → 缓解：tasks 1.1 前置核对；本条实施 [必须] 在 F-131 落地后 rebase 执行。
- [风险] 文案断言过严 → 措辞微调即红 → 缓解：按语义段组合、不逐字；三段清单写进组头注释。
- [风险] epoch 句柄断言依赖十进制位数 → 缓解：用 `[0-9]{9,}`（当前 10 位，跨位宽变化仍成立）。
- [风险] 同步 `rc=0` 用例复用 `RC_JOB_FILE_MAP` 机制 → 缓解：复用既有 `run_test_unit` 驱动（(7-e) 体例，`deploy/tests/entry-contract.test.sh:544-549`），不新造机制。
- [风险] 计数写死漂移（F-131 tasks 2.3 / 3.1 已写死 `pass=244`、`组内 11 → 18`）→ 缓解：本条 tasks 5.2 交接回写；验收只认实测汇总。
- [风险] 桩保真度不足（`delete` 无副作用）→ 本条不再主张同名面，故不构成断言可信度风险；真集群同名语义留待句柄编制 change 再议。

## Migration Plan

不适用：改动只在测试脚本内，随提交生效；回退 = revert `deploy/tests/entry-contract.test.sh` 的组 (17) 改动。无数据迁移、无部署步骤。

## Open Questions

1. **同步路径是否应进入确定性句柄 + 同名拒复用**（**已裁决 2026-11-24：本轮修断言，不修实现**）：依据三条——① 规范作用域：`./norms/AGENTS-deploy.md` §三:87 的「重名必须显式报错 / [禁止] 同名替换」写在 `test --async` 条目，同步条目 `:85` 无此义务；② 契约自身不自洽：归档 `refuse-duplicate-job-handle` 的 Non-Goal 明示不改句柄编制；③ 成本：同步改为确定性句柄会打穿 `test --collect` 的句柄解析（`deploy/deploy.sh:1186-1195`）、与在途 async 冲突、改同步重跑语义，属新契约须另立 change。本轮 (17-e) 改为可判定断言（D2），并把该方向留作后续 change 的立项候选（[禁止] 本条预支）。
2. **`job_run:920` 的前置 delete 是否保留**（**已裁决 2026-11-24：保留**）：现状对必不存在的 epoch 名发删除请求（死动作），且 `date +%s` 秒级粒度下同秒并发有误删在途同名 Job 的潜在风险（未验证）。保留的理由：① 该 delete 被 `(7-e)`（`deploy/tests/entry-contract.test.sh:549`）与 `(13-i)`（`:995`）以「防御 + 收证 = 2 笔」计数锁定，删除需连带改两处组外断言，超出本 change 的组 (17) 面；② 冲突前提是「同 layer + 同 app 的两条同步提交落在同一秒」，概率极低；③ 删掉后会失去「同名残留 Job 先清」这层兜底。**「同步路径防御 delete 的死动作 + 同秒并发误删风险」作为独立台账候选交治理线**（本 change [禁止] 改 `dev-notes/`，不在本条登记）。
3. **17 系三分支与文案三段义务是否升格进 `./norms/AGENTS-deploy.md` §三**（**已裁决 2026-11-24：不升格**）：§三 只承载行为义务（`:87` 的「重名 [必须] 显式报错失败、[禁止] 同名替换」）；具体文案与三分支处置的**权威落点 = `deploy/README.md:26`**。不升格的理由：① 升格会把 adapter 的措辞变成跨项目义务，换 adapter 就得复刻文案；② 改一句文案就要动规范，与「契约在 `norms/`、落点在本项目」的既有分工冲突；③ 真要统一措辞，那是一次独立的「文案契约」设计，须另立 change。本条组 (17) 的断言 [必须] 以 `deploy/README.md:26` 为文案依据。
4. 台账行号回写：F-131 行引用的 `deploy/deploy.sh:349` / `:1139` 在本树已漂到 `:364` / `:1173`（`dev-notes/issues.md:78`）；回写归台账单写者（本 change [禁止] 改 `dev-notes/`）。
5. **与 F-131 的计数口径**（**已处置 2026-11-24**）：F-131 的 `tasks 1.2` / `2.3` 已加「计数只在 F-162 落地前成立，其后以套件实测汇总为准」；本条 tasks 同样不写死总数（`以实测汇总为准`），两 change 计数口径已一致。
