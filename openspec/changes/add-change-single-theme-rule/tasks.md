# Tasks

## 1. `AGENTS-openspec.md`：新增 change 主题边界规则

- [x] 1.1 在 §一（openspec 与规范体系的边界）内新增一条：change [必须] 只承载**同一主题**（同一目标 / 同一能力面），出现跨主题内容时 [必须] 拆分为多个 change；验证：§一 出现该规则，含 `[必须]` 标记与「同一主题」判据
- [x] 1.2 在规则内点明与 `../AGENTS.md` §六.7「主题单一权威」的**对象差异**（前者指规范文件主题、本条指 change 主题），并声明本条为 change 主题的唯一权威；验证：该条含区分说明或对 §六.7 的指针
- [x] 1.3 更新 `AGENTS-openspec.md` 元数据；验证：「最后更新」改为 2026-10-11、「版本」+0.1，成对且无重复行

## 2. 集成验收

- [x] 2.1 运行 `python3 skills/_shared/tests/check_norms.py .`；验证：exit 0、无 error
- [x] 2.2 运行 `openspec validate add-change-single-theme-rule`；验证：无错误
- [x] 2.3 复核落点唯一；验证：全仓 grep「同一主题」在 change 边界语境下仅 `norms/AGENTS-openspec.md` 一处有规则正文，`norms/AGENTS-glossary.md` 的 `change` 指针仍指向 `AGENTS-openspec.md` §一
