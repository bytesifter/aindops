# Tasks

## 1. 根目录合规

- [x] 1.1 新建根 `LICENSE`（默认 MIT，版权人署名待人终审，见 design D7 与 Open Questions）；验证：文件存在且为完整许可证正文，根目录文件清单含 `LICENSE`（`./norms/AGENTS-docs.md` §1.1）

## 2. getting-started 入门文档

- [x] 2.1 新建 `docs/getting-started/installation.md`：安装主线（本仓获取 → `cli/` 开发模式安装），详尽参数引用 `cli/README.md` 不复述；验证：文中命令与 `cli/README.md` 一致，无跨层重复成文（design D6）
- [x] 2.2 新建 `docs/getting-started/quick-start.md`：目标项目接入路径（`and init` → `and update` → `and-env-ready` 就绪诊断 → 进入迭代环）；验证：步骤与 `cli/README.md` 快速开始一致且命令可执行

## 3. architecture/README 退役

- [x] 3.1 概览段（「仓库形态的工具」定位）并入 `docs/architecture/business.md` §1，删除 `docs/architecture/README.md`；验证：目录内仅枚举五篇（business / application / deployment / data / technology），无枚举外文件（`./norms/AGENTS-docs.md` §1.2）
- [x] 3.2 更新 `docs/roadmap.md` 三处 `./architecture/README.md` 引用改指 `./architecture/business.md`；验证：roadmap 中 `architecture/README` 零命中，改指目标锚可达

## 4. 运行者手册迁移

- [x] 4.1 迁移 `docs/ops-skills-manual.md` → `docs/user-guide/ops-skills-manual.md`（内容不变，篇内相对链接与元数据「相关文件」路径随迁修正）；验证：新路径存在、旧路径不存在、篇内链接可达
- [x] 4.2 同步活引用三处：`./norms/AGENTS-skill.md` §三 指针与「相关文件」行、根 `README.md` 仓库内容行、`docs/architecture/business.md` 手册引用两处；验证：活文档（`docs/`、`norms/`、根 `README.md`、`docs/roadmap.md`）中 `ops-skills-manual` 仅命中新路径，历史产物零改动（design D4）

## 5. skill-system 技术方案层

- [x] 5.1 新建 `docs/technical/skill-system/README.md`：总览 + 决策摘要（范围：12 skill 三族 + `skills/_shared/`；上游指针 `application.md` / `roadmap.md`）；验证：含决策摘要节且引用上游架构章节（`./norms/AGENTS-docs.md` §1.7）
- [x] 5.2 撰写 `governance-loop.md`（qualify→admit 交接契约、tidy→discard 报告即契约、硬顺序的设计理由）；验证：行为正文零复述（一律指针各 skill `references/`），交接两处与手册 §二 一致
- [x] 5.3 撰写 `audit-family.md`（五审计件判据来源与互补分工、替代守护边界）；验证：与五个审计 `SKILL.md` description 的反触发分工矩阵一致，无越权行为规则
- [x] 5.4 撰写 `shared-engine.md`（`_shared` worktree_\* 模块所有权、调用方矩阵、gate 口径指针）；验证：模块清单与 `skills/_shared/*.py` 实际文件一一对应，契约指针指向 `skills/_shared/references/` 相应文件
- [x] 5.5 撰写 `entry-matrix.md`（执行入口 × 操作对象矩阵，`application.md` §5 编排面的方案化展开）；验证：矩阵覆盖 12 skill 且与手册 §一 表可互证（数据同源，指针互引不双写）
- [x] 5.6 五篇格式与引用合规（无 `---` 分割线、标题层级递增、代码块标语言、每篇引用 `application.md` 上游章节、元数据尾）；验证：逐篇过 `./norms/AGENTS-docs.md` §1.4 检查清单

## 6. 声明面修正

- [x] 6.1 修正 `openspec/config.yaml` context 悬空指针（`AGENTS-worktree-governance.md §八` → `skills/and-env-tidy/references/governance-standards.md §八`），`schema:` 与其余字段不动；验证：全仓活文档无 `AGENTS-worktree-governance` 残留引用

## 7. 终检

- [x] 7.1 全量链接自检：本 change 涉及的 `docs/` 与规范文件互引的相对路径与 `§` 锚逐一可达；验证：无断链、无悬空锚、无循环引用死结
- [x] 7.2 运行全量单元测试与守卫套件确认无回归；验证：`cli` 单测与 `skills/_shared/tests/` 守卫全过，`openspec validate "fill-design-doc-gaps"` 无 error

## Workflow follow-up

- 归档在 feature 合入 master 之后于 master worktree 执行（`./norms/AGENTS-openspec.md` §六）。
- 可选复验：以 `and-design-audit` 对文档体系重跑一轮只读审计，确认六处 finding 全部闭环、无新增「未定义文档类型」标注。
