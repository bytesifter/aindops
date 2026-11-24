# 迭代三件套起草报告（2026-11-24）

- entry_fingerprint：`branch=feature/workitem-object-model` / `worktree=D:/code/andops/.agents/worktrees/workitem-object-model` / `host=session-de90bfd8-8224-4f15-8448-8e19576b1e97` / `session=session-de90bfd8-8224-4f15-8448-8e19576b1e97`
- 执行入口：当前项目（迭代目录唯一解析：`dev-notes/feature/2026.11.24-workitem-object-model/`，页脚「批次 2026.11.24 + 四条 change 清单 + 内容面 code」）

## 一、输入解析

| 输入 | 结果 |
|---|---|
| 迭代页脚 | 批次 2026.11.24；change 清单 = `add-workitem-roadmap-model` / `add-task-workitem-type` / `add-dispatch-parallel-criteria` / `sync-batch-dispatch-with-openspec-branch-rule`；内容面 code |
| change 工件 | 四条均 proposal + design + tasks 齐备，任务 45/45 完成 |
| diff 范围 | `git diff master...HEAD`：5 个提交、54 文件、+3805 / −151 |
| 既有三件套 | `requirements.md` 缺、`test-plan.md` 缺、`design.md` **存在但为占位** |

## 二、产出

| 文件 | 处置 | 说明 |
|---|---|---|
| `requirements.md` | **新建** | 12 条需求（R-1..R-12），含优先级依据、可验收判据、下游承接项 |
| `test-plan.md` | **新建** | 覆盖取舍 + 通过标准已填；分层表态三行按规则**留待人工确认**（未预填） |
| `design.md` | **未改动（冲突报告）** | 见下节 |

## 三、冲突报告：既有 `design.md`

现状：文件头 `# 迭代：workitem-object-model — 设计（进行中）`，正文仅「建树口径推演（三种场景 × 两侧条文）」一节 + 实例复核，**缺模板骨架要求的四个二级标题**：`背景与约束` / `决策摘要` / `关键取舍` / `下游承接项`。按 `docs_triad` 判据，该文件「去掉占位后结构 ⊇ 骨架」不成立 → 门禁阻断。

本 skill 规则：三件套已存在时只出「建议增补 / 冲突」，[禁止] 静默重写。可行处置三选一：

1. **迁移再生成（推荐）**：把「建树口径推演」表迁入 `openspec/changes/sync-batch-dispatch-with-openspec-branch-rule/design.md` 附节 → 删除迭代侧占位 `design.md` → 重跑本 skill 生成完整 design 草案（三件套同源）。
2. **就地补充**：保留现文，人工补齐四节（内容来源 = 四条 change 的 Context / Decisions / Risks），但两份来源不同（手工 + 派生）易分叉。
3. **保留不动**：准出前必然卡一次 triad，返工。

## 四、待人工确认（分层表态三行）——已确认

确认记录：2026-11-24，本会话用户裁决「三层全 needed」。

| 层 | 已写入 stance | 理由 |
|---|---|---|
| unit | needed | 引擎与四册 checker 改动均可在 pytest 内机械断言（本轮新增 35 项用例） |
| systest | needed | 跨文件一致性面（四 checker / precommit / `check_norms` / 契约守卫 / 指纹 par区对拍）需命令级 rc 判定；项目义务含 1 份 systest |
| e2e | needed | 项目义务恒含 1 份 e2e；规范裁决直接服务收口链，需演练链回归确认未破坏 |

## 四之二、design.md 处置——已按裁决执行

确认记录：2026-11-24，用户裁决「迁移再生成」。

- 原迭代占位 `design.md`（仅建树推演表）已**删除**；
- 推演表 + 实例复核迁入 `openspec/changes/sync-batch-dispatch-with-openspec-branch-rule/design.md`「附节：建树口径推演表」；
- 新 `design.md` 由本 skill 重新派生：背景与约束（10 条事实）/ 决策摘要（D1-D10）/ 关键取舍（5 条）/ 下游承接项（1 条 BREAKING）。

## 五、下游承接项（新发现，须登记）

本轮把 `AGENTS-docs.md` §1.8 白名单扩为四处、`layout.dev_notes` 增两册，并让 `precommit` 读取四本 checker。**下游项目经 `and update` 后若没有 `dev-notes/milestones.md` 与 `tasks.md`，`precommit` 会因「台账缺失」rc=2 直接变红**。

- 影响面：所有安装本体系的下游项目（双面：规范文本 + 随包 checker）。
- 建议归属：新建 change `seed-ledger-pages-on-update`（update 时播种空册，或 checker 对缺册「跳过并记因」），并记入台账（问题侧 F 或按判型走 D）。
- 本条已写入 `requirements.md`「下游承接项」表（BREAKING = 是），但**未登记台账**（本 skill 不写台账，登记走 `and-workitem-register`）。

## 六、未覆盖项与原因

- 证据未生成（本 skill 不跑测试、不写 `test-reports/`）；现有 `test-reports/parallel-sample.md|json` 来自 change 3 的实现取证。
- 台账重定交接（M 6 条 / T 3 条）未执行：属 master 侧单写者动作，见迭代 README「交接待办」。
- 分支未推送远端：准出阶段处理。
