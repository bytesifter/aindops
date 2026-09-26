## 1. Skill 骨架

- [x] 1.1 创建 `skills/audit-implementation/SKILL.md`：frontmatter（name/version/description 含触发与反触发词）+ 正文（声明源抽取、双向对照、四态判定、报告口径、边界、输出语言）
- [x] 1.2 创建 `skills/audit-implementation/references/audit-criteria.md`：四类声明源抽取方法论、门禁判定（声明冲突/空缺）、四态判定框架、报告口径——不含写死的声明类型或路径

## 2. 核心工作流

- [x] 2.1 Step 1 声明源抽取：① openspec（config.yaml context + change 产物）；② 规范（语言规范命名/格式化/注释/常量表格）；③ 架构文档（模块/选型/数据/部署/安全/集成）；④ 技术方案（包名/实现决策）——每条必引声明源位置；源缺失按「该层不存在」缺位处理
- [x] 2.2 Step 2 代码证据扫描：目录树/包结构、依赖清单、import 引用、格式化工具运行结果（确定性辅助，不写死类型）
- [x] 2.3 Step 3 双向对照四态判定：声明→代码（空头设计）、代码→声明（无依据/跑偏）、一致（自洽）；config.yaml context 为第一声明源精确对照目录/包结构
- [x] 2.4 Step 4 只读报告：按声明源分组，每条 finding 含声明位置/判定态/现状/基于声明的修改方向；保留规范 [必须]/[推荐] 语气，不引入严重度分级
- [x] 2.5 门禁：config.yaml 与架构文档声明矛盾（如模块数说法不一）时中断，输出「声明冲突清单」，只报事实不替设计拍板

## 3. 边界与部署

- [x] 3.1 description 锁定触发/反触发词：审计代码与设计自洽；change diff 落地 → openspec；设计文档体系 → audit-design-system；文章校验 → validate-article
- [x] 3.2 输出语言规则：报告简体中文，技术术语与代码标识符保留英文
- [x] 3.3 部署脚本 `skills/audit-implementation/sync.sh`：同步到 `~/.config/opencode/skills/audit-implementation/`
- [x] 3.4 自测：在本仓库试跑 skill，验证 Step 1 四类声明源抽取、Step 3 config.yaml 目录对照与四态判定（预期：本仓库 config.yaml 为空模板，报告「声明粒度不足」或空头设计）

> 本文档变更无需更新：本 change 纯新增 skill（audit-implementation），不改动既有代码、接口、配置项、架构或文档；不命中 AGENTS-docs.md 变更-文档映射表任何行。
