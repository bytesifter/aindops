# 规范体系审计报告

> 审计 skill：and-norm-audit（八维度只读审计）· 审计路由：准入时刻内容面审计（迭代 `2026.11.22-docs-restructure`，本轮变更 `norms/AGENTS-docs.md`）
> 审计对象所在树：feature worktree `D:\code\andops\.agents\worktrees\docs-restructure`（含本轮未合并变更）· 基线：`feature/docs-restructure @ 2aa18de7`
> 本轮 norms 侧 diff：仅 `norms/AGENTS-docs.md`（4 hunk：L30 子目录清单加 `reference/`、L45 新增契约类文档落点、L121 层 2 清单加 `reference`、页脚 3.8→3.9 / 2026-11-20→2026-11-22）；重点面 = docs 类型收敛 / 纯文档豁免（§1.8 L143/L149/L153） / 三件套判据（§1.8 L144/L150-L152）。

## 一行结论

- 确定性脚本（正确取根口径）**全绿**：`skills/_shared/tests/check_norms.py .` rc=0，findings=[], errors=0, warnings=0；八维度 **4 通过 / 2 待确认 / 2 不通过**；确证问题 3 条、待人工确认 2 条、信息·通用项 3 条。总判定：**黄**——与本轮 diff 直接相关的仅 1 条确证（`agents-defaults.yaml` `layout.docs` 缺 `reference/`）与 1 条待确认（L45 三类外延判据），其余 3 条为存量问题。

## 八维度判定板

| 维度 | 确定性 | 语义 finding | 判定态 |
|------|--------|-------------|--------|
| ① 归属与加载 | 脚本绿（norm-layer-membership 双向一致） | 存疑 1：`norms/business/AGENTS-docs-style.md` 未入根 `AGENTS.md` §二 层归属表（存量） | 待确认 |
| ② 交叉引用 | 脚本绿（norm-ref-exists / norm-anchor-resolves / skill-pointer-health） | 单向/环无命中（docs↔project、docs↔test 按主题分工非环）；可达性通用项人工验证全部通过 | 通过 |
| ③ 边界与重复 | — | 确证 2（其中 1 条本轮引入：`layout.docs` 缺 `reference/`；1 条存量：defaults 复述已删除的 `**分支**` 身份锚）+ 存疑 1（AGENTS-test.md 复述旧恒等式） | 不通过 |
| ④ 内部一致性 | 脚本绿（norm-chapter-number 章号连续） | 确证 1（存量）：AGENTS-docs.md L129 括号恒等 vs L143 多对多/无绑定 | 不通过 |
| ⑤ 可执行性 / 正确性 | 脚本绿（norm-platform-hint advisory 无红） | 存疑 1（本轮引入）：L45「接口 / 证据 / 声明 schema 的文档投影」三类外延无判据；事实纪律合规（L77-L79 案例已声明不作下游现状断言） | 待确认 |
| ⑥ 元数据 | 脚本绿（norm-metadata 全体齐全无重复；本轮已同步 3.9 / 2026-11-22） | — | 通过 |
| ⑦ 语言政策 | 脚本绿（norm-bold-modal / norm-shall-must / norm-en-emphasis 无红） | — | 通过 |
| ⑧ 时效性 | — | 三个外部参考链接已核实 HTTP 200（Standard Readme / Keep a Changelog / Contributor Covenant）；无过时断言命中 | 通过 |

## 确证问题区

| 维度 | 位置 | 事实 | 依据 | 证据强度 |
|------|------|------|------|---------|
| ③ 边界与重复 | `norms/agents-defaults.yaml` L102-L116（`layout.docs` 树） | 本轮 `AGENTS-docs.md` L30（子目录按有无决定清单）与 L121（层 2 清单）均已收入 `reference/`，但被 L30 声明为「完整布局」权威的 `layout.docs` 树未含 `reference/`——同一主题（docs 布局全集）两处清单不一致，**本轮变更引入** | 根 `AGENTS.md` §六.5（默认值分离：默认目录结构集中 defaults）+ §六.7（权威文件间同主题不得给出不一规则） | 语义·明确 |
| ③ 边界与重复 | `norms/agents-defaults.yaml` L136-L137 | `dev_notes` 布局树注释仍教页脚写「**分支** 全 ref / **批次**」并括注「worktree = 分支 = feature」，与权威 `AGENTS-docs.md` §1.8 L143（「`**分支**：<全 ref>` 已删除，不再作为身份锚或判定依据」「迭代与 worktree / 分支是多对多」）矛盾——**存量**（master 侧同样） | 根 `AGENTS.md` §六.7（主题单一权威） | 语义·明确 |
| ④ 内部一致性 | `norms/AGENTS-docs.md` L129 ↔ L143 | L129 布局条款括号仍写「（worktree = 分支 = feature）」，同文件 L143 声明制条款写「迭代身份……与 worktree / 分支**无绑定**」「多对多」——文件内同一事项两处说法不一——**存量** | ④ 内部一致性（审计通用项口径，见 and-norm-audit `references/audit-standards.md`） | 语义·明确 |

## 待人工确认区

| 维度 | 位置 | 事实 | 存疑理由 |
|------|------|------|---------|
| ① 归属与加载 | `norms/AGENTS-docs.md` L5 + 根 `AGENTS.md` §二 | L5 以承载义务方式引用 `./business/AGENTS-docs-style.md`（「README / 文档文风」），该文件不在 §二 层归属表任何层 | 语义·存疑（存量）：可解读为「业务可改覆盖文件不属层成员」或「漏登记」；§六.1 规定层成员仅在 §二 维护，该文件归属与加载条件无明文 |
| ③ 边界与重复 | `norms/AGENTS-test.md` L102 | 复述「迭代 = worktree = 分支 = feature」并指针 `./norms/AGENTS-docs.md` §1.8，与 L143「多对多 / 无绑定」矛盾、但与 L129 括号一致 | 语义·存疑（存量）：权威文件自身两处不一（见确证 ④ 项），复述方跟随哪端待人工裁决后同步 |
| ⑤ 可执行性 | `norms/AGENTS-docs.md` L45 | 新增条款「接口 / 证据 / 声明 schema 的文档投影」三类外延无判据（何谓「证据的文档投影」「声明 schema」无定义，`AGENTS-glossary.md` 未收「契约类文档」相关目） | 语义·存疑（本轮引入）：审计判定某文档是否「契约类」依赖延伸解释，机械复核不可全判定 |

## 信息·通用项区

| 维度 | 通用项 | 说明 |
|------|--------|------|
| ② 交叉引用（可达） | norms → skills/仓内路径引用逐一验证可达：`skills/_shared/templates/dev-notes/` 三模板（design / requirements / test-plan）、`skills/and-env-tidy/references/governance-standards.md` §八（L108）、`skills/and-feature-admit/references/integration-standards.md` §八（L100）、`dev-notes/README.md`、`dev-notes/feature/2026.11.08-converge-dev-notes-strata/test-reports/` | 非不合规 |
| ⑧ 时效性 | `AGENTS-docs.md` L232 三外链（github.com/RichardLitt/standard-readme、keepachangelog.com、contributor-covenant.org）2026-11-22 实测 HTTP 200 | 非不合规 |
| 运行注记（确定性脚本口径） | 任务原话命令 `python skills/_shared/tests/check_norms.py norms` 返回 **rc=1 / 23 error**，经核对全部为**取根错位假红**：脚本 argparse 语义 `norm_root` = 「规范体系根目录（含根 AGENTS.md）」（脚本 L623；skills_dir 默认 `<norm_root>/skills`，L651），传 `norms/` 致 norms 侧检查空转、skill 侧与 `mode-matrix.md` 全假红；以仓库根为参重跑（`check_norms.py .`）rc=0、0 finding。skill 契约同口径：引擎绑定 `check_norms.py <仓库根>` | 非不合规；准入方勿据 rc=1 判红，建议后续以仓库根口径执行 |

## 审计元信息与证据

**entry_fingerprint**（判据 `./base-definition.md` §七）：

| 项 | 值 |
|----|----|
| branch | `feature/docs-restructure @ 2aa18de7`（HEAD 实测 `2aa18de75b8f21e925dc3ba853a00c7775960512`，工作区干净） |
| worktree | `D:\code\andops\.agents\worktrees\docs-restructure` |
| host | `LAPTOP-54A5IK37`（Windows） |
| session | `audit-norm`（lead 委派子代理；会话 id 映射：N/A（宿主不支持会话映射）） |

**确定性脚本输出摘要**（正确取根口径，2026-11-22）：

- 命令：`python skills/_shared/tests/check_norms.py .`（cwd = feature worktree）
- 结果：`"findings": []`，`"summary": {"errors": 0, "warnings": 0}`，**rc=0**
- 覆盖检查项（14 项）：norm-layer-membership / norm-ref-exists / norm-anchor-resolves / norm-chapter-number / norm-metadata / norm-bold-modal / norm-shall-must / norm-en-emphasis / norm-platform-hint（advisory）/ norm-ref-direction（advisory）/ skill-discipline-header / skill-restatement / skill-pointer-health / skill-count-consistency——全部无发现。
- 对照运行（任务原话口径）：`check_norms.py norms` → rc=1、errors=23（norm-layer-membership 1 + skill-discipline-header 21 + skill-count-consistency 1），逐条核验为取根错位假红（被报缺失文件在 worktree 内均实测存在；见信息·通用项区）。

**重点面语义核查摘要**（本轮 diff 逐 hunk）：

1. **docs 类型收敛（L30 / L45 / L121）**：`reference/` 三处同步两处（AGENTS-docs.md 内部一致）、缺 `defaults layout.docs` 一处（确证 ③-1）；L45 契约落点与 L44「枚举外不属架构」、L48「未定义类型规则」衔接自洽；`docs/reference/contracts/` 与分支实际产物树一致（佐证）；L45 三类外延无判据（待确认 ⑤-1）。
2. **纯文档豁免（L143 / L149 / L153）**：声明制判定链（未声明从严 → 已声明机械复核 diff ⊆ 白名单 → exempt/not_applicable 一等结局）内部自洽；跨文件口径一致——`AGENTS-test.md` L107（G3 not_applicable、锚「§1.8『纯文档迭代豁免』」存在）与 `AGENTS-openspec.md` L36（change 任务面，不同主题不冲突）；`[禁止] 把 norms/、skills/ 视作纯文档` 与本轮内容面路由（norm 面必审）正交自洽。
3. **三件套判据（L144 / L150-L152）**：结构唯一权威 = `skills/_shared/templates/dev-notes/` 三模板（实测存在）；机械判据（标题集合 ⊇ 模板骨架 + 去 `<占位>` 非空 + R-<n> 互引）可执行；「判据读执行引擎旁的模板（不随被判 worktree 变化）」消除自指；与 `AGENTS-test.md` §139（三件套计入指纹）同向。
4. **本轮 diff 未触**的存量发现（确证 ③-2 / ④-1，待确认 ①-1 / ③-1）如各表所列，均已用 `git show origin/master:...` 复核确为存量。

**边界声明**：本报告为只读审计结论，未修改任何规范 / 代码 / 配置（仅按直接指令落盘本报告文件）；判定态与证据强度均为合规状态枚举与证据属性，非严重度 / 优先级分级；判定依据一律引自规范正文（根 `AGENTS.md` §六 与 `AGENTS-*.md` 条款）及 skill 内部权威 `references/audit-standards.md`，未引 openspec 工作台内部产物作为判据；修改由人决策。

**最后更新**：2026-11-22
**版本**：1.0
