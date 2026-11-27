# Proposal

## Why

F-149 登记的「表态理由与声明面不符」在本轮复核仍成立：门禁对 `not_needed` 只校 `reason` **非空**（`worktree_merge_check.py` 的 `extract_declared_stances`），命中即 `per_layer = skipped`。于是表态理由可以写**假事实**而照样放行——实案理由「`test_units` 未声明 systest 层」，而 `deploy/project.yaml` 的 `test_units` 明确声明 `andops` 有 `systest` 层。

同一份计划里还有第二重矛盾：散文写「三层建议全 needed」，表态段却把 systest 标 `not_needed`。`norms/core/AGENTS-test.md` §1.3 只定了「表态段与散文矛盾时以表态段为准、矛盾交 AI / 人判」，没有覆盖「表态**理由** vs 声明面事实」这一层。

声明面本来就可机械读（`test_units_of` 已解析 `layers`），只是没接进表态判定。

## What Changes

- **机械窄判（硬）**：层表态为 `not_needed` 时——若理由做了**否定声明**（含「未声明」或「not declared」且点到该层名），而声明面确有单位负该层义务（`_expected_units_for(layer, units)` 非空）→ 阻断，reason 写「表态理由与声明面矛盾：声明面 {units} 负 {layer} 义务（`deploy/project.yaml`）」。
- **声明面覆盖提示（软）**：`not_needed` 且声明面覆盖该层但不构成矛盾 → `notes` 记「声明面含该层义务，豁免需语义面留痕」，不进 `reasons`、不改 `allowed`。
- **语义层加固**（`gate-rubric.md` §三 `waiver`）：`not_needed` 的理由 [必须] 引用声明面结论（声明文件 + 行，或「人判」+ 依据 + 人 + 时间），无引用记 `needs_human`。
- **模板口径**（`templates/dev-notes/test-plan.md` 分层表态说明）：补一句「理由 [必须] 与声明面一致；与表态段互斥的「建议全 needed」类散文不要保留」——不改骨架小节，`docs_triad` 结构判据不受影响。
- 不改 §1.3 表态三态语义与 fence 格式（不新增字段，避免规范正文与 checker 连带改）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（表态判定接声明面；`notes` 与 `reasons` 分支）
- `skills/_shared/references/gate-rubric.md`（§三 `waiver` 判据一行）
- `skills/_shared/templates/dev-notes/test-plan.md`（分层表态说明）
- `skills/_shared/tests/test_worktree_merge_check.py`（三态用例：矛盾阻断 / 合法豁免 / 无声明面）
- 台账承接：F-149

## 上游引用

- 表态三态与义务分离：`norms/core/AGENTS-test.md` §1.3（语义不动）
- 义务单位与声明面 schema：`norms/core/AGENTS-test.md` §1.1、`norms/flow/AGENTS-deploy.md` §10.1
- 语义判据：`skills/_shared/references/gate-rubric.md` §三 `waiver`
- 台账承接：F-149
