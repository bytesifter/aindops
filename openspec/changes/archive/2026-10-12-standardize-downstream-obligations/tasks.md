# Tasks

## 1. C1 `AGENTS-docs.md` §1.8：requirements README 增「下游承接项」

- [x] 1.1 在 `dev-notes/requirements/<feature>/` 条目（第 104 行）内补 README 必备小节「下游承接项」，统一名称与形状，内容 = 对下游项目产生的契约义务（对象项目 / 要改什么 / 是否 BREAKING / 归属哪个下游 change），无影响时显式写「无」；验证：§1.8 该条目出现「下游承接项」字样与四项内容要点
- [x] 1.2 在 §1.8 明确「承接项是**记录**不是 change，下游 change 由下游项目自建」，避免被误解为跨项目 change；验证：§1.8 含该边界声明

## 2. C2 `AGENTS-docs.md` §三：变更-文档映射增行

- [x] 2.1 §三 表新增一行——变更类型「契约 / 破坏性变更影响下游项目」，判断关键词「契约 / 接口 / BREAKING / 下游 / 外仓」，必须修改的文档「`dev-notes/requirements/<feature>/README.md`（下游承接项）」；验证：§三 表出现该行且列数对齐
- [x] 2.2 复核与既有「破坏性变更 → `CHANGELOG.md`」行不冲突（前者记本项目对外变更日志，后者记下游承接义务），必要时在 §三「规则说明」中点明分工；验证：两行并存且不重复覆盖

## 3. 元数据与集成验收

- [x] 3.1 更新 `AGENTS-docs.md` 元数据；验证：「最后更新」改为 2026-10-11、「版本」+0.1，成对且无重复行
- [x] 3.2 运行 `python3 skills/_shared/tests/check_norms.py .`；验证：exit 0、无 error
- [x] 3.3 运行 `openspec validate standardize-downstream-obligations`；验证：无错误
