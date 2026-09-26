## 1. 加边界规则

- [x] 1.1 `AGENTS.md` §六 新增第 9 条「规范与 spec 边界」：规范内容（`AGENTS-*.md`）是文档，其变更走 `skip_specs`，不建行为 spec；`openspec/specs` 只保留 skill 行为契约

## 2. 退役 delta 自检

- [x] 2.1 核对 4 个 `REMOVED` delta 的需求数与主 spec 一致（`norm-layer-model` 10、`writing-norms` 13、`doc-lifecycle-flow` 2、`file-placement-enforcement` 5），验证：无遗漏/多余

## 3. 校验与收尾

- [x] 3.1 运行 `openspec validate retire-norm-content-specs --strict`，验证：无 ERROR
- [x] 3.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
- [ ] 3.3 归档（sync）后确认 `openspec list --specs` 只剩 5 个 skill 契约 spec（`validate-article`、`design-system-audit`、`implementation-audit`、`norm-audit`、`openspec-upstream-audit`），验证：4 个规范内容类 spec 已移除
