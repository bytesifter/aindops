# 迭代：align-declaration-surface（2026.11.27）

声明面对齐批：把两处声明面（默认值权威 `layout.docs` 与项目 context 参照系）追上规范正文的 docs 层 2 枚举；清除四处旧迭代身份恒等式；新增 BOM 守卫并接进准出门禁。

- 承载 3 条 change（见页脚清单）：`align-docs-layout-declaration` / `purge-legacy-iteration-identity` / `normalize-utf8-bom-guard`。
- 证据寻址默认落本目录 `test-reports/`（由准出阶段产出）。
- 内容面取 `mixed`：改动含规范正文与配套（`norms/`）、项目 context（`openspec/config.yaml`）、引擎检查器与准出标准（`skills/_shared/tests/`、`skills/and-feature-qualify/references/`）。

## 实施记录

### align-docs-layout-declaration

- `layout.docs` 补 `reference/` 行后，与 `norms/core/AGENTS-docs.md` §1.2 层 2 枚举逐项核对：枚举 10 项（charter / architecture / technical / reference / concepts / user-guide / api-reference / developer-guide / assets / getting-started）与树内行集完全一致，缺集与多集均为空（2026-11-27 实测）。
- 校验：`check_declaration_keys.py` rc=0（声明面键 0 处缺失）、`check_norms.py` rc=0（errors=0，warnings=11 为既有 advisory 清单，与 master 基线同数）、`agents-defaults.yaml` YAML 解析成功。
- 四落点一致性（`AGENTS-docs.md` §1.2 / `docs/README.md` 类型表 / `layout.docs` / `openspec/config.yaml`）：四处均含 `reference`，无相反表述；context 参照系补入 `technical/`、`concepts/`、`reference/contracts/` 后，`openspec context --json` 返回 `root.path` 非空、`openspec list --json` 正常（changes=3）。
- context 增量复核：`openspec/config.yaml` 全文零命中「必建」「条件必建」— 只列落点不复述 §1.2 规则。
- 三 checker 全绿：`check_norms.py` rc=0 / `check_docs.py` rc=0（`[docs] OK`）/ `check_declaration_keys.py` rc=0。

### purge-legacy-iteration-identity

- 清理六处旧恒等式：`AGENTS-docs.md` 布局条款（删括注 + 身份改指针）、`agents-defaults.yaml` 活迭代注释与页脚说明、`openspec/config.yaml` dev-notes 行、`AGENTS-glossary.md` 迭代词条、`AGENTS-test-flow.md` 落点句。
- 其中 glossary 与 test-flow 两处为**实施期复核新发现**（台账 F-153 只记四处），已回填本 change 的 proposal / design。
- 合法保留项：`agents-defaults.yaml:154` 的「原分支全 ref」属历史迭代目录归档锚，不是活迭代页脚口径；`dev-notes/` 存量 3 处为冻结审计报告，按 `AGENTS-docs.md` §1.8「不回改」不动。
- 复核：`norms/` 与 `openspec/` 检索「worktree = 分支」零命中；`AGENTS-test.md` 零命中（台账「:102 存疑」实为已清）；`check_norms.py` rc=0（errors=0、warnings=11 既有 advisory）、`check_declaration_keys.py` rc=0。

### normalize-utf8-bom-guard

- 新增 `skills/_shared/tests/check_bom_free.py`（白名单受管面 + 字节级判定）与夹具用例 `test_check_bom_free.py`（3 用例：带 BOM 红 / 干净绿 / 非受管面忽略）。
- 首次实跑命中**恰为预期 2 件**：`skills/_shared/tests/check_declaration_keys.py`、`test_worktree_value_fields.py`；清洗后受管面 BOM = 0，两文件内容不变（各 1 行首字节差异）。
- 镜像刷新：`local_copy_sync.py` 两轮共 mirrored 5（含新增 checker 与用例），`check_skill_copy_sync.py` rc=0（0 处不一致），镜像三件首字节均非 `EF BB BF`。
- 接线：`verify-standards.md` §三 前置门禁表由 13 行增至 14 行（第 14 门 BOM 守卫，恒适用、红即停）；按表内命令实跑 rc=0（0 处）。
- 七检查器全绿：`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_contracts` / `check_docs` / `check_skill_copy_sync` / `check_bom_free` 均 rc=0。
- 冻结面红线复核：`openspec/changes/archive` 与 `dev-notes` 存量 BOM 计数保持 24 / 19（全仓 45 → 43，减少的正是分发明面 2 件）；`openspec/changes/archive` 零改动。

**批次**：2026.11.27
**change 清单**：align-docs-layout-declaration, purge-legacy-iteration-identity, normalize-utf8-bom-guard
**内容面**：mixed

**最后更新**：2026-11-27
**版本**：0.1
