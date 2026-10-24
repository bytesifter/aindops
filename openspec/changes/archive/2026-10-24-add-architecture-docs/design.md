# Design

## Context

现状与约束（动机见 proposal.md - Why）：

- `docs/architecture/` 仅 `README.md`（系统概览 v1.4，158 行，8 个章节），内容质量可用，问题只在「未分篇 + 站错位置」。
- 分篇类型与覆盖要求由 `./norms/AGENTS-docs.md` §1.2 枚举锁定（业务 / 应用 / 部署 / 数据 / 技术）；文档格式由同文件 §1.4 锁定（无 `---` 分割线、标题层级递增、代码块标语言、UTF-8 / LF、[推荐] mermaid）。
- `agents-defaults.yaml` 的 `layout.docs` 只锁定 `architecture/` 目录落点，未定内部文件名——命名属项目自定。

## Goals / Non-Goals

**Goals:**

- 五个必备枚举类型各有独立分篇，每篇按 §1.2「覆盖内容」列自查完备。
- README 退化为纯导航，架构内容在分篇中保持单一来源（迁移即删，不复制）。
- 现有 README 的素材利用率最大化：八成内容搬家重组，新写集中在 technology.md 与 business.md 的「域划分主张」段。

**Non-Goals:**

- 不新建可选枚举类型（安全 / 集成与开放）。
- 不改写内容的事实口径：迁移章节保持原文语义，只做重组与指针化，不做「顺手更新」。
- 不建 `docs/technical/` 技术方案层（本 change 非升级类迭代）。

## Decisions

**D1 分篇文件名取英文 kebab-case**：`business.md` / `application.md` / `deployment.md` / `data.md` / `technology.md`。
备选：中文文件名（仓库无先例，git 与引用不便）；带 `-architecture` 后缀（目录名已表达，冗余）。依据：仓库既有命名惯例（`ops-skills-manual.md`、`articles/*.md` 均英文 kebab-case）。

**D2 README 瘦身为纯导航（约 30 行）**：保留一段定位与读者声明 + 分篇索引表（篇名 / 一句职责 / 覆盖的枚举类型）+ 指针（`../roadmap.md`、`../ops-skills-manual.md`、`../cli/README.md`）。
备选：保留精简版概览正文在 README——造成 README 与分篇双份内容，漂移风险高，违背迁移即删原则。README 版本号随重写升为 2.0。

**D3 内容映射按「来源章节 → 目标分篇」逐节搬运**：

| 目标分篇 | 迁移来源（现 README 章节） | 新写部分 |
|----------|---------------------------|----------|
| `business.md` | §3 Skill 全景（能力地图）、§4 三线表业务面（语义分工） | 业务定义与四域划分主张、迭代端到端流程图 |
| `application.md` | §2 分层图与层表、§3 家族表编排面、§5 共享引擎 + 四条契约缝合点、§7 扩展点 | 组合根一节（装配过程明确化） |
| `deployment.md` | §4 A/B 线部署过程、§7 常见漂移 | 分发拓扑图（重画）、环境清单、运行时依赖 |
| `data.md` | §2 声明面表、§6 落点表 | 无数据库形态总述、四类数据模型、数据流转图 |
| `technology.md` | —— | 技术栈清单、选型依据、`check_*` 自检器族、基础设施立场 |

**D4 跨篇内容归属唯一 + 指针互引**：同一事实只在一篇成文，其他篇指针引用。归属判例：三条时间线的**职责语义**归 `business.md`，**物理过程**归 `deployment.md`；四条契约缝合点归 `application.md`，`deployment.md` 只引用；数据落点表归 `data.md`。篇间引用用相对路径 + `§` 锚。

**D5 每篇统一骨架**：开头「定位与读者 + 不覆盖」短段（沿用现 README §1 风格）→ 按 §1.2 覆盖内容组织正文 → 结尾「最后更新 / 版本 / 相关文件」元数据（新篇版本 1.0）。mermaid 图代码块标注 `mermaid` 语言。

**D6 technology.md 选型依据的诚实口径**：仓库无「为什么 TS CLI / Python 判定脚本」的成文记录。写作时按现状可核实事实成文（栈清单、检查器族），动机缺记录处显式标「待维护者确认」，不编造依据。

## Risks / Trade-offs

- [迁移丢信息：158 行拆五篇，细节段落在搬运中被裁剪] → tasks 按来源章节建逐节核验清单，迁移完成后对照原 README diff 复查无遗漏。
- [跨篇指针断裂：五篇 + README 六文件互引，改锚漏改引] → 收尾任务做全量链接自检（相对路径 + `§` 锚逐一可达）。
- [technology.md 选型依据空缺：维护者输入不到位则该篇动机层薄] → D6 兜底：动机处标「待维护者确认」，不阻塞其他四篇。
- [实施期间 README 与分篇短暂并存双份] → 任务顺序上「先建分篇、后瘦 README」，同 change 内闭环，不跨提交窗口。

## Migration Plan

纯文档变更，无部署与回滚诉求：五篇落地、README 瘦身即可；`git revert` 单提交即可整体回退。

## Open Questions

- technology.md 的三条选型动机（TS CLI / Python 判定脚本 / markdown 规范载体）待维护者口述；不影响任务分解，实施时按 D6 处理。
