## 1. AGENTS-docs.md 规范层

- [x] 1.1 §1.2 目录树：`*-architecture.md` 条目改为 `architecture/` 目录（含枚举说明：必备 业务/应用/部署/数据/技术，可选 安全/集成与开放）
- [x] 1.2 新增未定义文档类型规则：文档类型 SHALL 有规范落点/枚举归属；未定义类型需人工确认（归档/迁移/新增类型）
- [x] 1.3 §2.3 编写要点：架构文档族改为 `docs/architecture/` 按枚举分篇
- [x] 1.4 §三 变更-文档映射表：架构行 `docs/*-architecture.md` → `docs/architecture/`
- [x] 1.5 更新版本/最后更新日期元信息

## 2. 链规范与主 spec

- [x] 2.1 AGENTS-project.md §6.3：架构（docs/*-architecture.md）→ 架构（docs/architecture/）
- [x] 2.2 AGENTS-openspec.md §二：② 架构文档（docs/*-architecture.md 对应章节）→（docs/architecture/ 对应章节）
- [x] 2.3 doc-lifecycle-flow 主规范：细化链架构落点改 `docs/architecture/`（MODIFIED delta 已在 specs/，apply 同步主规范）
- [x] 2.4 openspec-upstream-audit 主规范：proposal 上游引用架构落点改 `docs/architecture/`（MODIFIED delta 已在 specs/，apply 同步主规范）

## 3. skill 微调

- [x] 3.1 `references/audit-criteria.md` 抽取方法论：按枚举识别文档类型归属
- [x] 3.2 `references/audit-criteria.md` 报告口径：枚举外/未定义文档类型 → 标注「需人工确认归属」

## 4. 部署与验证

- [x] 4.1 重新部署 skill 到 `~/.config/opencode/skills/audit-design-system/`
- [x] 4.2 自测：全库 grep 确认无 `docs/*-architecture.md` 残留（skill 自身 references 例外检查）；对 myagent 试跑——预期 interface-architecture.md 判不属架构类型（未定义/枚举外）、4 篇真架构因目录未迁移而位置不合规
