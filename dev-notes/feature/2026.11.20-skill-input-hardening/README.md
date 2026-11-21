# 迭代：skill-input-hardening（skill 输入响应与入口锚点加固批）

## 范围

- 6 个 change 同树：`make-skill-inputs-executable`（F-117 根因主件：契约守卫 I6 升级「入参被引擎消费」断言 + 处置型 skill 必填 / 默认 / 停止联动）、`scope-and-shard-inventory-output`（D-24 引擎过滤与分片面，F-117 入参生效的机械前置）、`align-skill-entry-anchors`（F-107 入口权威表补全 + 锚点三分法）、`fix-check-json-arg-position`（F-91 `--json` 全参数扫描一行修）、`refuse-duplicate-job-handle`（F-60 同名 Job 非终态拒复用）、`harden-declaration-face-uniqueness`（F-39 声明面唯一性加固）。
- 改动面：`skills/_shared/tests/check_skill_contracts.py`（I6 断言）、`skills/_shared/worktree_inventory.py`（`--only` / `--item` / `--since` 过滤 + 分片输出）、`skills/_shared/references/safety-redlines.md` 与约 13 个 `SKILL.md`（入口权威表）、`deploy/deploy.sh`（`verb_check` 参数扫描 + `verb_test` Job 句柄探测）、`.dsh/andops.yaml` 声明面（唯一性守卫）；随包标准与模板同步。

## 说明

- 批次派发：本会话于 2026-11-20 锁定六条（F-117 / F-107 / F-39 / F-91 / F-60 / D-24，台账提交 `656bc6c9`，已推送 `origin/master`），按 `ledger-standards.md` §八批次形态建单树；人确认候选时聚焦「skill 没法响应输入 + 入口环节缺失」主诉。
- **F-118 处置**：无拟立 change 名（同源 D-25，台账记「不另立 change」），不入批；其现象面与测量口径随 `make-skill-inputs-executable` 的 proposal/design 一并记录（放大源 F-117 + D-24 本批均在）。
- 依赖关系：`scope-and-shard-inventory-output` 与 `make-skill-inputs-executable` 互相咬合（引擎先有过滤参数、skill 入参才能被消费）；实施顺序 [推荐] 引擎过滤面先行；其余四个 change 相互独立。
- 证据寻址默认落本目录 `test-reports/`。
- **F-118 现象面口径记录**（change `make-skill-inputs-executable` 4.4，只记口径不实现计量）：单次 `and-env-tidy` 常驻加载 ≈45.6KB（`SKILL.md` 6.8KB + `governance-standards.md` 20KB + `governance-report.md` 18.8KB），动手前即付；全仓无 token / 上下文字节计量。**计量对象** = 每 skill 常驻面（`SKILL.md` + 标准驱动章引用的 `references/`）+ 每次执行的落盘产出字节；**落点** = 本迭代 `test-reports/` 或治理报告「口径与记因」小节；**不实现** = 不进产品代码、不写守卫断言（实现归 D-25 `budget-and-slim-skill-context`）。

**批次**：2026.11.20
**change 清单**：make-skill-inputs-executable, scope-and-shard-inventory-output, align-skill-entry-anchors, fix-check-json-arg-position, refuse-duplicate-job-handle, harden-declaration-face-uniqueness
**内容面**：mixed
**分支**：feature/skill-input-hardening

**最后更新**：2026-11-20
**版本**：0.1
