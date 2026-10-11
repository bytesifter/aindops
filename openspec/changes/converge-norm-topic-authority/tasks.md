# Tasks

## 1. A1 `AGENTS-test.md`：删除内联测试树

- [x] 1.1 删除 §二 第 37–42 行的代码块（内联 `tests/` 树），保留第 35 行「结构默认见 `./norms/agents-defaults.yaml` 的 `layout.test`」指针；验证：`AGENTS-test.md` 全文不再出现 `├── unit/` 树块，且 §二 仍含指向 `layout.test` 的指针
- [x] 1.2 确认 `norms/agents-defaults.yaml` 的 `layout.test` 未被改动；验证：`git diff --stat norms/agents-defaults.yaml` 无输出
- [x] 1.3 复核 §四 末（第 129 行）同一指针仍在、与 §二 一致、未产生新重复；验证：全文仅存指针、无第二棵树块
- [x] 1.4 更新 `AGENTS-test.md` 元数据；验证：「最后更新」改为 2026-10-11、「版本」+0.1，成对且无重复行

## 2. A2 `AGENTS-openspec.md` §一：去复述

- [x] 2.1 §一 第 9 行改为指针：保留「规范内容变更走 `skip_specs`、`openspec/specs/` 只保留 skill 行为契约」的结论，依据指向 `../AGENTS.md` §六.9，不再抄规则正文；验证：该行含 `../AGENTS.md` §六.9，且不再逐字复述 §六.9 正文
- [x] 2.2 更新 `AGENTS-openspec.md` 元数据；验证：「最后更新 / 版本」成对且无重复行

## 3. A3 `AGENTS-deploy.md`：触发条件回归 §二

- [x] 3.1 首部「归属」行改为「归属：触发层（触发条件见 `../AGENTS.md` §二）」，删除复述的触发条件；验证：该行不再出现「开发 / 修改项目 `deploy/`，或运行收口 / 看管 skill」这类复述
- [x] 3.2 首部「读者」行补「废弃 skill」，与 `../AGENTS.md` §二 触发条件保持一致；验证：读者行含「废弃」
- [x] 3.3 更新 `AGENTS-deploy.md` 元数据；验证：「最后更新 / 版本」成对且无重复行

## 4. A4 `AGENTS-language.md` §7.1：划清与 §六.3 的边界

- [x] 4.1 §7.1 引言声明其为「**散文**译法参考」，并加一句「**规范文件内**的模态标记以 `../AGENTS.md` §六.3 三档为准」；验证：§7.1 含该指针句，且表内译法行一字未改
- [x] 4.2 更新 `AGENTS-language.md` 元数据；验证：「最后更新 / 版本」成对且无重复行

## 5. 集成验收

- [x] 5.1 运行 `python3 skills/_shared/tests/check_norms.py .`；验证：exit 0、无 error（尤其无 `norm-metadata` / `norm-anchor-resolves` / `norm-bold-modal`）
- [x] 5.2 运行 `openspec validate converge-norm-topic-authority`；验证：无错误
- [x] 5.3 全仓 grep 复核残留；验证：`norms/AGENTS-test.md` 无内联测试树、`norms/AGENTS-openspec.md` 无 §六.9 复述、`norms/AGENTS-deploy.md` 无触发条件复述
