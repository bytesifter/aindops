## 1. doc-lifecycle-flow 主规范

- [x] 1.1 修改 `openspec/specs/doc-lifecycle-flow/spec.md`：细化链定义「愿景文档（roadmap/北极星）」→「愿景文档（docs/roadmap.md）」
- [x] 1.2 修改同文件「升级逐层向下」场景「先更新愿景（roadmap 任务）」→「先更新愿景（docs/roadmap.md 任务）」

## 2. AGENTS-docs.md

- [x] 2.1 §1.2 目录树：补 `roadmap.md` 与 `*-architecture.md` 条目，developer-guide/ 注释改为「开发贡献/本地开发（development.md）」
- [x] 2.2 §1.1 根目录文件表：补 AGENTS.md（[必须]，指针式入口）
- [x] 2.3 §2.3 编写要点：架构文档行改为多文件化表述（架构文档族整体覆盖 概览/组件/数据流/部署，单篇按视角含相应组成）
- [x] 2.4 §三 变更-文档映射表：架构行改指向 `docs/*-architecture.md`，新增「愿景/路线图变更 → docs/roadmap.md」行
- [x] 2.5 更新版本/最后更新日期元信息

## 3. AGENTS-project.md

- [x] 3.1 §6.3 细化链「愿景（roadmap/北极星）」→「愿景（docs/roadmap.md）」
- [x] 3.2 §6.3 升级流程「先更新愿景（roadmap 任务）」→「先更新愿景（docs/roadmap.md 任务）」
- [x] 3.3 更新版本/最后更新日期元信息

## 4. AGENTS-openspec.md

- [x] 4.1 §二 上游引用完整性「① 愿景/路线图（roadmap + 任务 ID）」→「① 愿景/路线图（docs/roadmap.md + 任务 ID）」
- [x] 4.2 更新版本/最后更新日期元信息

## 5. 验证

- [x] 5.1 全库 grep 确认无残留「roadmap/北极星」「developer-guide/architecture.md」落点表述（skill 自身 references 例外检查）
- [x] 5.2 对 myagent 项目试跑 audit-design-system，验证门禁放行进入三关（预期：抽取模型完备，无冲突/空缺中断）
