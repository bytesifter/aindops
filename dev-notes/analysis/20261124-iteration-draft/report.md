# 迭代三件套起草报告：entry-contract-convergence

- 执行指纹（entry_fingerprint）：branch = `feature/entry-contract-convergence`；worktree = `D:\code\andops\.agents\worktrees\entry-contract-convergence`；host = `session-de90bfd8-8224-4f15-8448-8e19576b1e97`；session = `session-de90bfd8-8224-4f15-8448-8e19576b1e97`
- 生成时刻：2026-11-24
- 生成者：`and-iteration-draft`

## 一、输入解析结果

| 输入 | 实际取值 |
|---|---|
| 迭代目录 | `dev-notes/feature/2026.11.24-entry-contract-convergence/`（页脚声明制：`**批次** 2026.11.24` + 5 条 `**change 清单**`） |
| change 清单 | `guard-job-worktree-snapshot`（F-59）、`pin-contract-test17-evidence-sandbox`（F-131）、`fix-entry-contract-dup-assertions`（F-162）、`document-async-verbs-and-ns-derivation`（F-99）、`sync-deploy-port-verbs`（F-89） |
| change 工件 | 5 × （`proposal.md` / `design.md` / `tasks.md`），均 `3/3` done、`specs` skipped、`openspec validate --strict` 全绿 |
| diff 范围 | `git diff master...HEAD` = **空**（本分支尚无提交，全部产物为未跟踪文件） |
| 既有三件套 | **均不存在** → 本次为创建，非覆盖 |

> **diff 为空的处置**：草案内容以 change 工件（proposal What Changes / design Decisions / tasks 验收面）为主源，未以 diff 为辅证。准出前 [必须] 先把本轮改动固化提交，否则「实现 ↔ 需求」的呈现性无法由 diff 对拍（`docs_triad` 只判齐备与互引，不判一致性，但 `and-feature-qualify` 的一致性核对会因此无面可取）。已在本报告「未覆盖项」记入。

## 二、草案清单

| 文件 | 需求条数 | 结构（二级标题集合） | 备注 |
|---|---|---|---|
| `requirements.md` | 10 条（R-1～R-10） | 需求清单 / 优先级 / 判据摘要 / 下游承接项 | 每条附可观察判据；R 编号全迭代唯一 |
| `design.md` | 12 条决策（D1～D12） | 背景与约束 / 决策摘要 / 关键取舍 / 下游承接项 | 决策按 change 归属标注，含备选否决理由 |
| `test-plan.md` | 三层槽位 + 5 条通过标准 | 覆盖取舍 / 分层表态 / 通过标准 | 表态段**未预填**（见第四节） |

**需求 ↔ 决策 ↔ change 映射**：

| 需求 | change | 主决策 |
|---|---|---|
| R-1、R-2、R-3、R-4 | `guard-job-worktree-snapshot` | D1 / D2 / D3 / D4 |
| R-5、R-6 | `pin-contract-test17-evidence-sandbox` | D5 / D6 |
| R-7 | `fix-entry-contract-dup-assertions` | D7 / D8 |
| R-8、R-9 | `document-async-verbs-and-ns-derivation` | D9 / D10 |
| R-10 | `sync-deploy-port-verbs` | D11 |
| （跨 change） | — | D12 同文件段落切分与页脚版本单点推进 |

## 三、冲突 / 建议增补

- **无覆盖冲突**：三件套此前均不存在，本次为创建；[禁止] 覆盖规则未被触发。
- **建议增补（待后续轮次）**：`test-reports/` 尚未创建，属准出侧产物（`and-feature-qualify` 产出），本 skill 不生成。
- **可复核性提醒**：R-6 的「破树红态」必须在**未修树**上取证，否则守卫自证不成立；这是本轮唯一的时序敏感证据（先红后绿，不可倒序补做）。

## 四、人的唯一确认点：分层表态（**已确认**）

起草纪律：只给建议 + 理由，[禁止] 预填 `needed` / `not_needed`。**确认结果（2026-11-24）：三层均 `needed`**，已写入 `test-plan.md` 的表态段。

| 层 | 裁决 | 理由 |
|---|---|---|
| unit | **needed** | 入口脚本（`deploy/deploy.sh`）改动必须有离线单测兜底；契约套件本身即 unit 层载体 |
| systest | **needed** | 改动落在 `deploy/` 域，项目声明的 systest 义务单位覆盖该域 |
| e2e | **needed** | R-9 / R-10 的行为与文档一致性只能在目标机全动词链下观察；R-6 的破树红态也落该层 |

- 记录栏：确认人 = 会话用户（本项目负责人，经会话内确认）；确认时刻 = 2026-11-24；确认形态 = 三层全 `needed`、无 `not_needed`。

## 五、未覆盖项与原因

| 项 | 原因 |
|---|---|
| 分层表态三行 | 按纪律不预填，等人确认（本报告第四节给建议） |
| `test-reports/` 与任何证据 | 本 skill 不跑测试、不生成证据（归 `and-feature-qualify`） |
| diff 面 | 本轮尚无提交，`master...HEAD` 为空；准出前需先固化提交 |
| `lifecycle.json`（C 表） | 归准出侧创建（F-161 已登记该缺口），不在本 skill 面 |
