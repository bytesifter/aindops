---
name: aind-project-audit
version: 0.1.0
description: "项目审计（能力 · 只读发现）：按 norms/core/AGENTS-audit.md 三维度模型与行登记簿对项目三对象（A 架构 / B 迭代 / C 代码）跑行——机械行跑 scripts、语义行 AI 判定，产出循环对账表（新发现 / 在途 / 待复审 / 已沉淀 / 未检查面）与待登记清单，登记由人触发 aind-workitem-register。当用户要审计 / 体检项目、查规范冲突 / 历史遗留 / 目标偏离 / 重复 / 边界模糊、按维度点名审计（树模型 / 符合性 / 规范体系自洽）时使用。反触发：技术文章走 aind-article-validate；环境五面诊断走 aind-env-diagnose、环境巡检走 aind-env-inspect、在途看板走 aind-worktree-audit、准入判定走 aind-feature-assess（四者为流程内嵌判定 / 盘点件，非审计面）；修复问题走台账派发流程，不回本 skill。"
metadata:
  requires:
    bins: [python3, git]
---

# aind-project-audit 项目审计

本 skill 是**审计面项目域唯一入口**（能力 · 只读发现）：按维度模型与行登记簿对项目三对象（A 架构 / B 迭代 / C 代码）执行行审计，产出循环对账表与待登记清单。**只发现不修**，处置一律走台账。

## 目标（终态，AI 判定）

产出只读审计报告：**循环对账表五态**（新发现 / 在途 / 待复审 / 已沉淀 / 未检查面）+ 各格判定板（每格一行判定态）+ findings（断言 / 证据指针 / 复现命令 / T 级）+ **待登记清单**稳定小节（交人触发 `aind-workitem-register`）。

## 执行入口

用户点名触发（按维度点名或全量点名）；输入为项目根。读 `norms/core/AGENTS-audit.md` §三 抽取矩阵；blocked 格（`blocked_by` 非空）停跑并计入「未检查面」，[禁止] 静默跳过。报告 [必须] 落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据见 `skills/_shared/references/base-definition.md` §七）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `audit` | 能力 | 知识 | observe→assess | — | — | report |

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 组点名 / 单格点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `root` | 必填 | — | 路径 | skills/aind-project-audit/scripts/footer_freshness.py <仓库根> | 停止并报原因 |
| `scope` | 可选 | 全量非 blocked 行 | 维度名 / 对象域子点名 / 行编号 | 不适用（无引擎消费面） | 取声明默认 |

- `root`：待审计的项目根；`scope`：点名范围（维度名 树模型 / 符合性 / 规范体系自洽；维度②对象域子点名 文档面 / 代码面 / change面 / 历史 / 跨对象；或行编号）。

## 安全红线（永久 · 不随档位放宽）

- **只读不自动修**：[禁止] 修改任何被审计对象；修复一律走台账派发流程。
- **[禁止] 写台账**：登记由人触发 `aind-workitem-register`（单写者纪律）；本 skill 只产「待登记清单」。
- **不发明规范外标准**：判定依据一律引自规范正文 / 矩阵格子断言；[禁止] 引入严重度 / 优先级分级、[禁止] 发明规范未给出的豁免。
- **无复现命令的意见不算 finding**：T4 事实与 T1 判断 [必须] 分列。

## 需要做的事（义务）

- **[义务] 抽矩阵**：读 `norms/core/AGENTS-audit.md` §三 取格子清单（编号 / 组 / 断言 / 引擎 / 状态 / blocked_by），不假设格子集合。
- **[义务] 选格与停跑**：按点名维度（或维度②对象域子点名）或全量选非 blocked 行；blocked 格计入「未检查面」并注明阻塞条件。
- **[义务] 跑格**：机械格执行 `scripts/` 对应脚本；语义格按分域 references（norm-face / docs-face / code-face / change-face）判定细则执行，每条判定 [必须] 落证据指针。
- **[义务] 循环对账**：按 `references/audit-run-standards.md` 汇五态对账表（新发现 / 在途 / 待复审 / 已沉淀 / 未检查面）；关闭行所属格子下轮 [必须] 复跑（先机械预检：关闭依据 commit 可达 / 归档目录在场）。
- **[义务] 悬空提醒**：报告产出时比对上轮待登记清单与台账登记行，悬空项写入「上轮清单悬空」小节。
- **[义务] 报告**：双口径（结论页 + 证据附录）落 `dev-notes/analysis/<日期>-project-audit/`；[禁止] 含修复动作。

## 停止（目标塌）

- 找不到 `norms/core/AGENTS-audit.md` 或其 §三 矩阵 → 声明缺位并停，[禁止] 凭记忆重建格子。
- 分域 references 缺失对应判定细则 → 该组标「未验证」并停该组，[禁止] 臆断判定。
- 台账不可读导致在途对账无法进行 → 在途态标「未核」，其余态照常出。

## 标准驱动

- 全量格表 / 循环语义 / 产出边界 [必须] 运行时引用 `norms/core/AGENTS-audit.md`（唯一权威）。
- 执行纪律与五态对账 [必须] 引用 `references/audit-run-standards.md`；分域判定细则引用 `references/{norm,docs,code,change}-face.md`。
- 层级边界：规范（权威）→ 本 skill（工具，只读）→ 被审计对象；只做发现，[禁止] 判断规范本身合理性（元规则层评审属人工 / 外部）。

## 反触发

- **技术文章**校验 → `aind-article-validate`。
- **环境五面诊断 / 巡检 / 在途看板 / 准入判定** → `aind-env-diagnose` / `aind-env-inspect` / `aind-worktree-audit` / `aind-feature-assess`（流程内嵌判定 / 盘点件，非审计面）。
- **登记 / 定级 / 派发 / 关闭** → `aind-workitem-register` / `grade` / `dispatch` / `close`。
- **修复实施** → 台账派发后的 propose / apply 流程，不回本 skill。

## 与共享模块的协作边界

- 机械格运行时调用本 skill `scripts/`（footer_freshness / tag_closeout / upstream_lint）；确定性 checker（如 `check_norms`）路径经根 `AGENTS.md`「规范一致性检查器」声明获取，绝对路径运行。
- 其余 `./skills/_shared/` 运行时模块不依赖；守卫与收口套件非本 skill 编排对象。

## 维度一览（权威源：`norms/core/AGENTS-audit.md` §三）

| 维度 | 行 | 判定细则 |
|------|------|------|
| ① 树模型 | C4、BC1 | 树词族判据 = `AGENTS-audit.md` §2.1；引擎 `scripts/tree_view.py` |
| ② 符合性 | D1–D3（文档面）/ I1–I4（代码面）/ U1–U3（change面）/ C1、C2、C6、C9、C10（历史）/ X1–X7（跨对象） | `references/docs-face.md` / `references/code-face.md` / `references/change-face.md` / `references/conformance-face.md` |
| ③ 规范体系自洽 | N1–N8、C3、C5、C7、C11（andops 特殊：仅自查形态适用） | `references/norm-face.md` |
