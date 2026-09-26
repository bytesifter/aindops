## 1. AGENTS-openspec.md：薄钩子化 + skill 表更正

- [x] 1.1 §一 删除 TDD 整张表，改为指针「TDD 排列见 `./AGENTS-project.md` §6.1」，验证：`AGENTS-openspec.md` 不再出现「编写测试->实现代码」表格
- [x] 1.2 §二 各钩子表的「检查动作」改为引用权威源（`./AGENTS-project.md` §6.1/§6.2/§6.3 或 `./AGENTS-docs.md` §三），不再复述规则正文，验证：钩子表仅含「阶段 / 触发时机 / 检查 / 依据」
- [x] 1.3 §二 archive 表中 `config` 一致性两条与 `./AGENTS-project.md §6.2` 的逐字重复改为指针，验证：两文件该两条不再逐字相同
- [x] 1.4 §四 skill 表按 `.opencode/skills/openspec-*` 实装更正（删 `new-change`/`continue-change`/`verify-change`，补 `sync-specs`/`update-change`），验证：表内每一项在 `.opencode/skills/` 存在
- [x] 1.5 更新 `AGENTS-openspec.md` 元数据（最后更新/版本），验证：成对且无重复行

## 2. AGENTS-language.md：引用单向

- [x] 2.1 删除 §3.1 指向 `./AGENTS-docs.md` 的「详细规则详见」句，语言规则留在本文件，验证：文件内不再引用 `AGENTS-docs.md`
- [x] 2.2 删除 §3.2 指向 `./AGENTS-comments.md` 的「详细规则详见」句，验证：文件内不再引用 `AGENTS-comments.md`
- [x] 2.3 核对 §3.3 提交信息语言规则自洽（格式可指针 `./AGENTS-project.md §5.1`），验证：语言与格式职责不重叠
- [x] 2.4 更新 `AGENTS-language.md` 元数据，验证：成对且无重复行

## 3. AGENTS-docs.md：去双写

- [x] 3.1 §1.5 语言规则改为指针 `./AGENTS-language.md`（保留"注释规范见 comments"的格式指针），验证：不复述中文要求/专有名词/中英空格规则
- [x] 3.2 §1.7 细化链与「升级类必须有」改为指针 `./AGENTS-project.md §6.3`，保留技术方案文件落点（目录/文件构成），验证：两文件不再重复细化链与「不得以 design.md 充当」
- [x] 3.3 更新 `AGENTS-docs.md` 元数据，验证：成对且无重复行

## 4. AGENTS-project.md：去双写

- [x] 4.1 §5.1 删除语言部分（描述用中文/开源例外/产物中文），改为指针 `./AGENTS-language.md`，保留 Conventional Commits 格式与禁止无意义词，验证：语言规则不在本处复述
- [x] 4.2 §5.2 确认为临时文件通用权威（存放 + 通用清理），验证：与 `notebook §三` 不重复存放规则
- [x] 4.3 §6.3 确认为文档生命周期流程权威，验证：与 `docs §1.7` 不再重复
- [x] 4.4 更新 `AGENTS-project.md` 元数据，验证：成对且无重复行

## 5. AGENTS-notebook.md / comments.md / python.md

- [x] 5.1 `notebook §三` 存放规则改为指针 `./AGENTS-project.md §5.2`，保留文档项目清理时机（归档前/每周），验证：不再复述"临时文件放 temp/"
- [x] 5.2 `comments.md §2.3` 保留 → `./AGENTS-language.md` 单向指针；`§六` 索引中 TS/Go 引用补锚点 `§3.10`/`§4.8`，验证：无「§文档注释」这类无锚点引用
- [x] 5.3 `python.md:202` 门禁指针由 `./AGENTS-openspec.md §二` 改为 `./AGENTS-project.md §6.2`，验证：指针指向存在且正确的小节
- [x] 5.4 更新三文件元数据，验证：成对且无重复行

## 6. 校验与收尾

- [x] 6.1 运行 `openspec validate dedupe-norm-cross-references --strict`，验证：无 ERROR
- [x] 6.2 运行 `.githooks/check-spec-consistency.sh`，验证：输出 `OK`
- [x] 6.3 全量扫描引用与重复，验证：①无「详见 ./AGENTS-docs.md/./AGENTS-comments.md」类死引用；②无「A→B 且 B→A」循环；③openspec.md 与 project.md 无逐字重复段落；④comments.md 索引引用均有 `§x.y` 锚点
