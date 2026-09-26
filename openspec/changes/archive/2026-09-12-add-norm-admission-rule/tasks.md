## 1. 落「规范准入」

- [x] 1.1 `AGENTS.md` §六 新增第 8 条「规范准入」：内容去向总则（约定/已核实事实→规范；默认值→`agents-defaults.yaml`；项目特定信息→项目 `config.yaml` 的 `context`；未核实事实→不进；代码/脚本/测试/密钥/数据→不进；项目根 `AGENTS.md` 指针式）
- [x] 1.2 校对第 8 条为**指针式**：默认值/事实两类引用 §六.5 与 §六.6，不重复其正文；验证：与 §六.7「主题单一权威」不冲突

## 2. 校验与收尾

- [x] 2.1 运行 `openspec validate add-norm-admission-rule --strict`，验证：无 ERROR
- [x] 2.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
