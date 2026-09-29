# Tasks

## 1. 新建 norms/AGENTS-test.md

- [x] 1.1 创建 `norms/AGENTS-test.md`，含 §一 测试分层（单元/系统内/端到端三层：职责、目录、运行时机、成本），并验证：三层定义完整，对齐愿景「验证分层」（便宜的检查在本地、贵的在远程）
- [x] 1.2 完成 §二 测试目录（`tests/unit/`、`tests/integration/`、`tests/e2e/`）与 §三 测试计划（Test Plan：`docs/testing/<topic>/` 落点 + IEEE 829 / ISO 29119 引用 + 团队增量），并验证：§三 为引用化形态（引用 + 链接 + 增量，不复述官方章节）
- [x] 1.3 完成 §四 测试过程（TDD 原则 + 质量门禁）与 §五 语言专项（各语言测试框架约定），并验证：内容与后续从 project/code 迁移的规则一致
- [x] 1.4 添加 `AGENTS-test.md` 尾部元数据（最后更新 2026-09-29、版本 1.0、相关文件），并验证：元数据字段存在且无重复行

## 2. 测试规则收拢（project / code / openspec 改指针）

- [x] 2.1 `AGENTS-project.md` §6.1（TDD）/§6.2（质量门禁）规则正文移入 `AGENTS-test.md` §四，原处改为指针引用，并验证：project 内不再含 TDD/质量门禁规则正文，仅留指针
- [x] 2.2 `AGENTS-code.md` §1.5（测试）/§3 各语言测试约定移入 `AGENTS-test.md` §五，原处改指针，并验证：code 内不再复述测试规则，仅留指针，且 §1.5 的 3 条团队增量全部保留在 test.md
- [x] 2.3 `AGENTS-openspec.md` 钩子表测试引用由 `./norms/AGENTS-project.md` §6.1/§6.2 改为 `./norms/AGENTS-test.md` §四，并验证：openspec 内无旧引用残留

## 3. 层归属表与 layout 更新

- [x] 3.1 `AGENTS.md` §二 程序项目层新增 `AGENTS-test.md` 一行，并验证：§二 层表含测试规范行，其余行未变
- [x] 3.2 `agents-defaults.yaml` 新增 `layout.test`（tests/unit、tests/integration、tests/e2e 分层），并验证：layout 含三分层结构
- [x] 3.3 更新各文件版本号与「最后更新」（AGENTS.md 4.3→4.4、AGENTS-project.md 4.3→4.4、AGENTS-code.md 1.0→1.1、AGENTS-openspec.md 2.5→2.6），并验证：各文件尾部元数据存在且无重复行

## 4. 集成验证

- [x] 4.1 运行 `openspec validate --all` 确认全绿
- [x] 4.2 全量 grep 确认 `norms/` 内无指向被迁移条文的失效引用（TDD/质量门禁旧锚点、code §1.5 旧引用），且 `AGENTS-test.md` 引用目标全部存在
- [x] 4.3 运行 `and-norm-audit` 对改动后体系抽查通过（八维度，重点 ③ 边界与重复 / ④ 内部一致性 / ⑥ 元数据）
