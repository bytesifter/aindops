# Proposal

## Why

声明制已是迭代身份的唯一权威，但旧恒等式「worktree = 分支 = feature」仍在多处残留（台账记四处，实施期复核新增两处，合计六处），且在同一份规范文件内部自相矛盾。

- 权威（声明制）：`norms/core/AGENTS-docs.md:144`——「迭代身份由**声明**确定，与 worktree / 分支**无绑定**；`**分支**：<全 ref>` 已删除」。
- 同一文件内矛盾：`norms/core/AGENTS-docs.md:130` 的布局条款仍括注「一次迭代（worktree = 分支 = feature）一个目录」。
- 默认值侧：`norms/agents-defaults.yaml:141`（活迭代行注释含同一恒等式）、`:142`（页脚说明仍教写「页脚 `**分支**` 全 ref / `**批次**`」）。
- 项目 context 侧：`openspec/config.yaml:12`（dev-notes 行含同一恒等式）。
- 台账列 `norms/core/AGENTS-test.md:102` 记「存疑」；复核（2026-11-27，本树）该文件已无该恒等式 → 本 change 不改 `AGENTS-test.md`，台账记「已清」。

实证（F-153 证据）：`dev-notes/feature/2026.11.22-docs-restructure/README.md:17` 在声明制落地后仍新写 `**分支**：feature/docs-restructure`——注释与布局条款还在教旧写法，声明制落地被持续拖住。

## What Changes

- `norms/core/AGENTS-docs.md:130`：删括号恒等式，改为「一个迭代一个目录」，身份口径指向同文件 §1.8 声明制（[禁止] 复述该节正文，只留指针）。
- `norms/agents-defaults.yaml:141`：删注释中的恒等式；`:142`：页脚说明改为「`**批次**` + `**change 清单**`」，删「`**分支**` 全 ref」。
- `openspec/config.yaml:12`：dev-notes 行删恒等式。
- `norms/core/AGENTS-glossary.md` 的「迭代」词条：改为「迭代 ⊃ change」+ 与 worktree / 分支无绑定（多对多）+ 声明制身份权威（实施期复核新发现，台账 F-153 未列）。
- `norms/flow/AGENTS-test-flow.md`：落点句的「（迭代 = worktree = 分支 = feature）」改为指针「迭代身份见 `AGENTS-docs.md` §1.8 声明制」（同上，新发现）。
- `skills/_shared/worktree_merge_check.py` 的 `resolve_iteration`：页脚无 `**分支**` 时按声明制放行（唯一候选 + 含 `**change 清单**`），口径对齐入口 `deploy.sh` 的 `iter_dir`；补两条回归用例（实施期发现：本批新建的声明制迭代 README 被门禁判 `mismatch`，说明引擎侧未跟上声明制——与 F-02 同源，属引擎侧）。
- 不改存量迭代 README 的旧 `**分支**` 行（判据 `AGENTS-docs.md:144`：「存量迭代的旧 `**分支**` 行读入忽略、不回改」）。
- [禁止] 在本 change 内改入口解析实现（F-02 是实现面，另案）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `norms/core/AGENTS-docs.md`（布局条款一行）
- `norms/agents-defaults.yaml`（`layout.dev_notes` 两行注释 / 说明）
- `norms/core/AGENTS-glossary.md`（「迭代」词条一行）
- `norms/flow/AGENTS-test-flow.md`（落点句一行）
- `openspec/config.yaml`（context dev-notes 行）
- 分发面：`norms/` 随 `and update` 复制 → 下游新建迭代不再照抄 `**分支**` 行
- 校验：`check_norms.py` / `check_declaration_keys.py` 复跑；`AGENTS-docs.md` 属规范正文，不参与 core 快照（`check_core_snapshot.py:42` 排除 `AGENTS-*.md`），无需重生成快照
- 台账承接：F-153（F-10 / F-02 为同域关联，不在本 change 范围）

## 上游引用

- 迭代身份声明制（唯一权威）：`norms/core/AGENTS-docs.md` §1.8（`:144`）
- 布局与页脚字段：`norms/core/AGENTS-docs.md` §1.8 迭代层
- 默认值分离：根 `AGENTS.md` §六.5
- 台账承接：F-153
