## 1. `AGENTS-project.md §6.3` 固化为细化链唯一权威

- [x] 1.1 在 §6.3 补显式小标题「细化链（权威源）」，确认层清单、层间顺序、各层落点、必须性、缺位规则四类信息齐全；验证：`§6.3` 含小标题，且逐项覆盖（读回确认）

## 2. `AGENTS-docs.md` 去重改指针

- [x] 2.1 `§1.2` 删除与细化链重复的落点与「有升级迭代则必须」表述，改为指针「细化链落点与必须性见 `AGENTS-project.md` §6.3」；`§1.7` 已指向 `§6.3`，保持不动；验证：`§1.2` 不再单独声明 roadmap/architecture/technical 的必须性，且含指向 `§6.3` 的指针

## 3. `agents-defaults.yaml layout.docs` 标注（决策 i）

- [x] 3.1 在 `layout.docs` 补注「链相关目录（愿景/架构/技术方案）为强制落点，权威见 `AGENTS-project.md` §6.3，非可覆盖默认」，目录内容保留；验证：`layout.docs` 含该指针说明，且三项目录内容仍在

## 4. 验证

- [x] 4.1 运行 `bash .githooks/check-spec-consistency.sh`，确认输出 `OK: 规范自一致性校验通过`
- [x] 4.2 复核：`AGENTS-project.md §6.3` 为唯一权威、`AGENTS-docs.md §1.2` 已去重、`agents-defaults layout.docs` 已标注；验证：`rg` 复核三处表述
- [x] 4.3 运行 `openspec validate consolidate-refinement-chain-norm`，确认 change 通过校验
