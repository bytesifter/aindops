# Tasks

## 1. AGENTS-docs.md §1.8 补全 requirements / proposals 规则

- [x] 1.1 在 `norms/AGENTS-docs.md` §1.8 迭代层补全 `requirements/` 与 `proposals/` 规则：落点 `dev-notes/requirements/<feature>/` 与 `dev-notes/proposals/<feature>/`，按 feature（一次迭代/change 的功能点）分目录、kebab-case，目录内 `README.md`（总览）+ 按需拆篇（单一主题一篇）；验证 §1.8 中出现 requirements 与 proposals 的落点与命名规则正文（grep 可命中）
- [x] 1.2 在 §1.8 迭代层补一句边界声明：`dev-notes/` 与 `docs/` 承载完整文档（权威），openspec 落地层（`openspec/changes/<x>/` 的 proposal/design）是加工/引用层，引用迭代层与规划层文档而非替代；验证该边界句存在且与 `AGENTS-project.md` §6.3「技术方案不得以 design.md 充当」不冲突
- [x] 1.3 校验 §1.8 修改后：迭代层五子域均有落点定义（governance / requirements / proposals / test-plans / test-reports），无孤儿；验证五子域落点在 §1.8 或其指向文件（AGENTS-test.md §三、governance-standards.md §八）均可定位

## 2. agents-defaults.yaml layout.dev_notes 同步

- [x] 2.1 修改 `norms/agents-defaults.yaml` `layout.dev_notes`：`requirements/` 与 `proposals/` 注释补全为「按 feature 分目录 + README 拆篇，权威见 AGENTS-docs.md §1.8」，与 governance/test-plans/test-reports 注释风格一致；验证两行注释含「按 feature」「§1.8」字样且 YAML 解析正常

## 3. 元数据与整体校验

- [x] 3.1 更新 `norms/AGENTS-docs.md` 尾部元数据：「最后更新」改为 2026-09-30，「版本」升一档（对齐 §六.2），验证两字段已更新且无重复行
- [x] 3.2 运行 `openspec validate add-dev-notes-requirements-proposals-norms --strict`，验证：无 ERROR（skip_specs 声明生效，不要求 spec delta）
- [x] 3.3 全局 grep 确认无残留「requirements/ 与 proposals/ 只有注释无正文」的孤儿状态（即 §1.8 有正文、defaults 有同步注释），验证 grep 关键词命中预期位置
