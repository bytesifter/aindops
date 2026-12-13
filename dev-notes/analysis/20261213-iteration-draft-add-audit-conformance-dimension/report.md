# 迭代三件套起草报告：add-audit-conformance-dimension

- entry_fingerprint：branch = `feature/add-audit-conformance-dimension`；worktree = `D:\code\andops\.agents\worktrees\add-audit-conformance-dimension`；host = `LAPTOP-54A5IK37`；session = `lead`（DSH 宿主 root agent）
- 身份自证：`feat_dir` = `add-audit-conformance-dimension`；迭代目录 `dev-notes/feature/2026.12.13-add-audit-conformance-dimension/`（本报告随起草新建，页脚指针见该目录 README.md：批次 2026.12.13 / change 清单两项 / 内容面 mixed）
- 日期：2026-12-13

## 输入解析

| 输入 | 结果 |
|---|---|
| 迭代页脚 | 目录与本轮新建（缺失 → 按页脚声明制创建：批次 2026.12.13 / change 清单 / 内容面 mixed / 分支） |
| change 工件 | `openspec/changes/add-audit-conformance-dimension/`（proposal / design / tasks 全可读）+ `openspec/changes/add-meta-rule-content-boundary/`（同构）——同分支双 change 承载 |
| diff 面 | `master...HEAD` = 两 change 的 proposal/design/tasks + AGENTS.md（§六.11）+ AGENTS-audit.md（2.0→2.1）+ AGENTS-skill.md（§四从属行）+ SKILL.md / audit-run-standards / conformance-face / 四 face 归属 + 守卫测试 + `.dsh` 镜像 |
| 既有三件套 | 不存在 → 按 §三「文件缺失时创建」产出草案（无覆盖冲突） |

## 草案清单

| 产物 | 内容要点 |
|---|---|
| `README.md` | 迭代页脚身份锚（批次 / change 清单 / 内容面 / 版本 1.3.0） |
| `requirements.md` | R-1..R-10（两 change 合并编号，全迭代唯一）：三维度立法 / 符合性语义与基址 / conformance-face / 守卫三断言 / 口径同步 / §六.11 修宪 / 登记簿瘦列 / 单权威 / 扫漏条款 / 守卫扩展；优先级与判据摘要逐条（判据 = 守卫断言 + 版本号 + checker rc） |
| `design.md` | 决策摘要 D1–D13（三维度模型 / 义务注册表 / 维度③ / 基址两形态 / 三态映射 / 维度① / 点名口径 / 守卫 / §六.11 立法 / 登记簿瘦列 / 吸收与单权威 / 扫漏 / 双 change 承载）+ 关键取舍四条 |
| `test-plan.md` | 覆盖取舍（机器可判定面为重心）+ 分层表态三槽位（留空待人裁）+ 通过标准（逐层可判定命令与计数） |

## 人的唯一确认点（待确认三行）

| 层 | 草案建议 | 建议理由（摘要） |
|---|---|---|
| unit | needed | 守卫测试 6 断言 + 全量 pytest 是本轮全部可观察判据的机器承载（基线 975 passed） |
| systest | needed | shell 守卫套件覆盖规范 / 契约 / 副本守卫面回归（本轮触碰 norms 与 skills 面） |
| e2e | not_needed | deploy/ 与入口动词零触碰（merge_check 触碰面复核确认） |

三行 [禁止] 由起草预填——人裁后写入 `test-plan.md` 表态段，确认人 / 时间随录。

## 未覆盖项与原因

- 语义面复核（立法与现实的符合性、登记簿扫漏首轮实跑）：不在三件套义务内，由准出阶段一致性核对与后续维度②审计承载。
- `cli` 单位与 e2e 部署域：触碰面为零，证据义务随人裁表态（若 needed 由 qualify 补齐）。
- 迭代三件套的分层表态正式化：待人裁（本报告为唯一待确认点）。

## 第二轮起草（变更后复核，2026-12-13）

触发：三件套起草后，change `add-meta-rule-content-boundary` 追加第 5 组任务（design D16——对象模型去项目化 + 行登记簿迁出，AGENTS-audit.md 2.1 → 2.2），三件套部分判据与决策随实现演进过时。按 §三 出「建议增补 / 冲突」清单（[禁止] 覆盖，待确认后应用）：

| # | 文件 | 类型 | 现状 | 建议 |
|---|---|---|---|---|
| 1 | requirements.md R-1 判据 | 修正 | 「§3.3.1–3.3.3 行表含 29 既有格 + X1–X7…」——行表已迁出 norm | 改「登记簿（`references/cells.md`）三维度段含 29 既有格 + X1–X7 各恰一次、按维度归位，AGENTS-audit.md 无行表残留且登记簿指针在场（守卫断言①绿）」 |
| 2 | requirements.md R-7 判据 + 需求本体 | 修正 + 增补 | 「…列头恰为四列；页脚版本 2.1」——版本已 2.2 且登记簿迁出 | R-7 本体改「登记簿瘦列**并迁出至 `references/cells.md`**（单能力簿记进 skill）…版本 2.2」；判据改「cells.md 列头恰为四列、N 行锚指 §六.x；AGENTS-audit.md 版本 2.2 且无行表残留（守卫断言④绿）」 |
| 3 | requirements.md 需求清单 | 增补 | 缺对象模型去项目化需求 | 新增 R-11「三对象语义定义 + 落点两形态（自查投影标注 / 指针按被审项目声明解析），解落点与本项目强耦合」（判据：§1.1 两形态句在场；守卫断言①绿佐证） |
| 4 | design.md 决策摘要 | 增补 | 缺 D16 决策 | 新增 D14「对象模型去项目化 + 登记簿迁出（§六.11 贯彻到底）」——理由：换 skill 不成立的簿记不得占 norm；v2.1 只删列未消除静态枚举（用户复检发现）；备选否决：登记簿留 norm |
| 5 | test-plan.md 覆盖取舍 + 通过标准 | 修正 | 覆盖取舍「AGENTS-audit.md（三维度 + 瘦身）」；通过标准「AGENTS-audit.md §3.3 列头恰为四列」 | 覆盖取舍补「登记簿迁出 cells.md」；通过标准改「cells.md 列头恰为四列且 29 格 + X1–X7 各恰一次；AGENTS-audit.md 无行表残留 + 登记簿指针在场」 |

无冲突项（三件套意图与本轮实现一致，均为随实现演进的判据 / 决策过时）。

## 确认与应用记录（第二轮）

- **增补五条**：确认人 = 会话用户，2026-12-13 → 已全部应用（R-1 / R-7 判据修正、R-11 新增、design D14、test-plan 断言面同步）。
- **分层表态**：unit = needed / systest = needed / e2e = not_needed，确认人 = 会话用户，2026-12-13 → 已写入 test-plan.md 表态段。

**最后更新**：2026-12-13
**版本**：1.1
