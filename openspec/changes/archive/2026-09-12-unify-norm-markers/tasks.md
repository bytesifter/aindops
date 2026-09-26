## 1. 模态词统一为方括号

- [x] 1.1 `AGENTS-java.md`、`AGENTS-java-spring-cloud.md`：加粗模态词 → 方括号，验证：两文件不再有 `**(必须|禁止|推荐|参考)**`
- [x] 1.2 `AGENTS-ts.md`、`AGENTS-ts-vue.md`：同上，验证：无加粗模态残留
- [x] 1.3 `AGENTS-go.md`、`AGENTS-python.md`：同上，验证：无加粗模态残留
- [x] 1.4 `AGENTS-project.md`、`AGENTS-notebook.md`、`AGENTS-openspec.md`：同上，验证：无加粗模态残留
- [x] 1.5 `AGENTS-article.md`、`AGENTS-docs.md` 残留各 1 处：同上，验证：无加粗模态残留

## 2. 中英 / 中文数字空格 sweep

- [x] 2.1 对所有 `AGENTS*.md` 补中英 / 中文数字间半角空格，跳过代码块与行内代码，验证：抽样段落排版正确、代码块未被改动

## 3. 防回退检查

- [x] 3.1 `.githooks/check-spec-consistency.sh` 增加「禁止加粗模态词」检查（`\*\*(必须|禁止|推荐|参考)\*\*`），验证：`test-check-spec-consistency.sh` 通过

## 4. 校验与收尾

- [x] 4.1 运行 `openspec validate unify-norm-markers --strict`，验证：无 ERROR
- [x] 4.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
- [x] 4.3 扫描确认：全体系无加粗模态词残留；非模态加粗强调未被误改
