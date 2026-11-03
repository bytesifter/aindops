# Proposal

## Why

测试契约三声明面两个 change（`declare-test-units-obligation`、`declare-test-activation-and-carrier`）准出时，双代理一致性核对记录了 9 条 finding（2 WARNING + 7 SUGGESTION，清单唯一权威 = `dev-notes/test-reports/declare-test-activation-and-carrier/consistency-report.md`），按核对纪律「只读不改、交后继」全部记账放行。两个 change 现已归档，这批遗留成为测试契约演进的唯一未收口尾巴：其中 WARNING 级的折叠指示符缺口意味着 `name: >` 形状的畸形声明会被门禁与入口同构静默接受，`AGENTS-deploy.md` §10.1 明令的「[禁止] 多行折叠……解析失败按声明不可处理（fail-closed）」在 value 指示符这一形态上执行不完整；其余 8 条为契约口径散落与归档文档失真，拖久会持续误导读者与实现者。

## What Changes

- **折叠指示符拦截（WARNING，行为缺口）**：`worktree_merge_check.py` 与 `deploy/deploy.sh` 的同构受限解析器在 value 位遇 `>` / `|` 等多行折叠指示符时，不再静默截断为字面值，改为按「声明不可解析」fail-closed 报错（对齐 §10.1 形状禁令）；`skills/_shared/tests/test_worktree_merge_check.py` 畸形清单补折叠用例。
- **全层豁免路径声明损坏可见（SUGGESTION）**：unit / systest 全部被计划表态段显式豁免时，损坏的 `test_units` 声明面当前不进 reasons 即放行——附非阻断提示，保声明面损坏可见（豁免语义不变，仍合法放行）。
- **carrier 证据字段口径收敛（SUGGESTION ×2）**：`AGENTS-test.md` §3.2「必含字段」清单补 `carrier` 及其空省略约定（主题单一权威收敛回 §3.2，AGENTS.md §六.7）；`deploy/deploy.sh` `evidence_emit` 注释「§3.2 补：carrier 记 null」改为与实际行为（空省略字段）及 §3.2 相符；`templates/test-report.md` 的「必带」措辞指回 §3.2。
- **§1.3 消费契约指针修正（SUGGESTION）**：`AGENTS-test.md` §1.3「消费契约见 `./norms/AGENTS-deploy.md` §10.1」指针落空（§10.1 只承载声明面形态）——改为指向实际承载处或本节自足写死。
- **模板结构声明收敛（SUGGESTION）**：`templates/test-report.md` 自称 report.md 结构「唯一权威」与 `evidence_emit` 实际渲染结构的既有差异收敛——明确模板管形状约定、渲染面管实际产出，声明措辞不再互斥。
- **测试计划数字勘误（SUGGESTION）**：`dev-notes/test-plans/declare-test-activation-and-carrier/README.md:33`「三份证据」与 :4「义务 4 份」的数字歧义修正（unit 层 andops / cli 两个义务单位）。
- **归档 design.md 勘误（WARNING，文档失真）**：归档产物 `openspec/changes/archive/2026-11-01-declare-test-activation-and-carrier/design.md` Risks 段旧稿（:85「本仓 deploy.sh 只实现 local 装配」）与决策 3（:65 本仓实现 shared-runner）矛盾，更新 Risks 段为实现期核实后的结论。

不引入新系统行为契约，不改变门禁判定语义（折叠拦截是 §10.1 已有禁令的执行补全；全层豁免仍合法放行）。

## Capabilities

本项目 spec 机制已由 `remove-specs` change 退役（AGENTS.md §六.9：「openspec/ 仅作变更工作台，不设 specs」；config.yaml 禁止区：「禁止重建能力 spec 目录」）。本 change 的行为约束权威落点为 `norms/AGENTS-test.md` / `norms/AGENTS-deploy.md`（正文随本 change 修订），与两个前置 change 同款处理，已在 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

- 无（spec 机制已退役，见上）

### Modified Capabilities

- 无（同上）

## Impact

- **门禁**：`skills/_shared/worktree_merge_check.py`（解析器折叠拦截、全层豁免提示）+ `skills/_shared/tests/test_worktree_merge_check.py`（新增畸形用例；现 39 用例基线）
- **入口**：`deploy/deploy.sh`（同构解析器折叠拦截、`evidence_emit` 注释修正）
- **规范**：`norms/AGENTS-test.md`（§1.3 指针、§3.2 字段清单；版本号 bump）、`norms/AGENTS-deploy.md`（如 §10.1 需补一句消费侧指引；版本号 bump 视改动而定）
- **模板 / 指引面**：`skills/_shared/templates/test-report.md`（结构声明措辞、carrier 必带指回 §3.2）、`skills/_shared/references/verification-pipeline.md`（carrier 字段描述如需对齐）
- **归档勘误**：`openspec/changes/archive/2026-11-01-declare-test-activation-and-carrier/design.md`（Risks 段）、`dev-notes/test-plans/declare-test-activation-and-carrier/README.md`（数字口径）
- **装配面副本**：`skills/` 改动命中共享引擎脚本与模板，`.opencode/skills/` 运行期副本须随轮同步（local_copy_sync 口径，mirrored 面）
- **下游影响面**：门禁新拦截形态仅影响「声明含折叠指示符」的项目——现网 andops 声明（`deploy/project.yaml`）为平铺形状，不受影响；测试证据面无字段增删，历史证据对账不受影响
