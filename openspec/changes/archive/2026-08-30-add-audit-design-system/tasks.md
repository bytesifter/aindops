## 1. 规范条款

- [x] 1.1 在用户级 `AGENTS.md` 写入根 AGENTS.md 指针式入口条款：程序项目根 AGENTS.md 应为入口指针，指向规范体系与 config.yaml，禁止复制权威源内容，保持精简
- [x] 1.2 更新 AGENTS.md 版本/最后更新日期（保持规范文件头元信息一致）

## 2. Skill 骨架

- [x] 2.1 创建 `skills/audit-design-system/SKILL.md`：frontmatter（name/version/description 含触发与反触发词）+ 正文（规范引导发现、文档模型抽取、三关校验、报告模板、输出语言）
- [x] 2.2 创建 `skills/audit-design-system/references/audit-criteria.md`：抽取方法论（识别文档类型/落点/结构/内容）、门禁判定（冲突/空缺）、三关通用框架、报告口径——不含写死的文档类型或路径

## 3. 核心工作流

- [x] 3.1 Step 0 规范引导发现：读项目根 AGENTS.md 指针 → 定位规范体系 → 判定项目类型 → 确定适用规范集（配置/文档项目按声明缺位处理）
- [x] 3.2 Step 1 自动抽取文档模型（门禁）：从规范文本抽取 doc_types + 每类 location/structure/content，每条必引规范依据；冲突/空缺即中断只报事实
- [x] 3.3 Step 2-4 三关校验：位置/结构/内容对照抽取模型校验，不内置任何类型/路径
- [x] 3.4 Step 5 报告双模板：文档审计报告（依据/现状/修改方向）；规范中断报告（仅冲突清单）

## 4. 边界与部署

- [x] 4.1 description 锁定触发/反触发词：审计设计文档体系；change 审计 → audit-openspec；文章校验 → validate-article
- [x] 4.2 输出语言规则：报告简体中文，技术术语与代码标识符保留英文
- [x] 4.3 部署脚本 `skills/audit-design-system/sync.sh`：同步到 `~/.config/opencode/skills/audit-design-system/`
- [x] 4.4 自测：在本仓库试跑 skill，验证 Step 0-1 抽取流程与门禁行为（预期：抽取文档模型时发现规范冲突/空缺，按设计中断）
