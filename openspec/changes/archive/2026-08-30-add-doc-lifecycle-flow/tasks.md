# tasks.md - add-doc-lifecycle-flow

## 1. 流程规范（AGENTS-project.md）

- [x] 1.1 在 AGENTS-project.md §六 新增 6.3「文档产物生命周期流程」：定义 愿景→架构→技术方案→openspec change→代码 细化链；升级从最早的愿景开始逐层向下，技术文档完成后才生成 change
- [x] 1.2 补充"change 开工前上游确认"义务：上游缺失先补上游（含升级类 change 必须先有 docs/technical/），上游未同步则 tasks 含同步任务
- [x] 1.3 更新 AGENTS-project.md 版本号与修订记录

## 2. openspec 协作规范（AGENTS-openspec.md）

- [x] 2.1 在 AGENTS-openspec.md §二 propose 检查新增「上游引用完整性」行：proposal 引用三层上游（愿景任务 ID / 架构章节 / 技术方案路径），技术方案为升级类必须层，缺失层显式标注
- [x] 2.2 更新 AGENTS-openspec.md 版本号与修订记录

## 3. 文档规范（AGENTS-docs.md）

- [x] 3.1 AGENTS-docs.md §一 新增技术方案落点：docs/technical/<topic>/（README 总览 + 按需拆篇，每篇引用上游架构章节；升级类必须有）
- [x] 3.2 AGENTS-docs.md §三 变更-文档映射表新增技术方案类变更行
- [x] 3.3 更新 AGENTS-docs.md 版本号与修订记录

## 4. 审计 skill（skills/audit-openspec/）

- [x] 4.1 实现 audit-openspec SKILL.md（四维审计工作流：L1 引用完整性 / L2 结构质量 / L3 一致性；面向新 change，生成后手动执行）
- [x] 4.2 实现 lint.py（L1 确定性检查：grep proposal 三层引用路径，技术方案为升级类必须）
- [x] 4.3 实现 references/ 权威源（审计四维判定标准 + 红线清单 + 适用范围：新 change、手动执行、存量不审）
- [x] 4.4 测试 audit-openspec：对本 change 做 dogfood 审计（本仓库为配置项目，细化链不适用，应输出合理的"声明缺位/存在性缺失"报告），确认 skill 可用

## 5. 验证与记录

- [x] 5.1 运行 openspec validate 确认 change 合法
- [x] 5.2 确认三处规范文件修改相互独立可回滚
