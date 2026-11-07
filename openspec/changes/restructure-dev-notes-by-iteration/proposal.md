# Proposal

## Why

迭代层文档（`dev-notes/`）的三件套与测试证据长期用着两套键：证据侧 `dev-notes/test-reports/<分支派生名>/` 早已是迭代键（实测 97 个目录），文档侧 `dev-notes/requirements|proposals|test-plans/<change>/` 仍是 change 键（30 / 19 / 51 个目录），其中 77 个键只在证据侧出现。于是一个携带 5 个 change 的分支在文档侧没有归属目录（实测 `add-host-clean-skill` 分支：5 个 change、4 个有测试计划、0 个有需求与技术方案），门禁按 change 逐个判定只会吐 5 条 missing——既拦不住，也补不上。

同时门禁只判「三目录在 / README 非空壳 / 互引可检」，不判规范点名的内容要素（需求清单 / 优先级 / 判据摘要 / 下游承接项）。实测下游承接项仅 47% 覆盖、场景矩阵 18%、需求覆盖 2%；因为缺一份三件套模板，作者只能抄最近一篇，薄文档被反复复刻（「模板即事实标准」）。这正是「又缺少需求 / 技术 / 测试三类方案」的实际成因。

## What Changes

- **迭代优先布局**（**BREAKING**）：`dev-notes/<YYYY.MM>-<feat_dir>/`，一次迭代（worktree / 分支）一个目录；目录内含 `README.md`（迭代索引 + 页脚锚）、`requirements.md`、`design.md`、`test-plan.md`、`test-reports/`、`changes/`（按需拆篇视图）。`requirements|proposals|test-plans|test-reports` 四个父目录停止扩展，存量原地保留、退出判据域。
- **门禁输入键从 change 换为迭代**（**BREAKING**）：`worktree_merge_check.py` 的 `--change` 降为可选（仅参与 `task_completeness`，只报数、不阻断），新增按分支解析迭代目录；三方案、测试计划、测试证据一律按迭代键判定。
- **入口解析迭代目录**：`deploy/deploy.sh` 新增 `iter_dir()`，从分支反查 `<批次>-<feat_dir>`，以迭代 `README.md` 页脚的 `**分支**`（全 ref）确认为准。解析失败（缺失 / 歧义 / 名字与页脚声明不符）落回旧路径并把「缺迭代目录」显式报出——搬运不丢证据。
- **门禁不回落旧路径**：解析不到迭代目录即阻断，沿用 `docs_triad` 既有「fail-closed、无过渡期」口径；`master` 等非迭代执行单元不在三方案判据域内。
- **模板作结构权威**：新增 `skills/_shared/templates/dev-notes/{requirements,design,test-plan}.md`，并定下模板三段契约——fence 外说明与规则、`markdown` fence 内骨架、`<占位>` 表示未填。门禁从骨架取二级标题集合，要求文档 ⊇ 骨架、且每节去掉纯占位行后非空；模板不可读或骨架为空即 fail-closed。判据取**执行引擎旁**的模板（模板变更须先入 master，判据不随被判对象变化）。
- **术语与索引**：`AGENTS-glossary.md` 补「迭代 = worktree = 分支 = feature（`feature ⊃ change`）」；新增 `dev-notes/README.md` 静态说明页（命名规则 / 目录分类 / 三件套清单），不维护实时索引。
- **迁移**：本变更不迁在途分支（4 个 feature 分支保持原貌），也不迁 219 个归档 change 与 100 个旧文档目录；合入 master 后，存量在途文档由后续独立迭代在新 worktree 内修复（补建迭代目录 + 按模板补齐结构 + 重取一轮证据）。

## Capabilities

### New Capabilities

- 无。本项目不设 `specs/`（`AGENTS.md` §六.9），本 change 无 spec 级行为变更，`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 规范：`norms/AGENTS-docs.md` §1.8（布局与判据改写、要素清单移入模板并留指针）、`norms/AGENTS-test.md` §3.1 / §3.2（计划与证据落点、双路径并集）、`norms/AGENTS-glossary.md`。
- 引擎：`skills/_shared/worktree_merge_check.py`（迭代解析、`docs_triad` 改文件判据、`resolve_evidence` / `_scan_dirs` / `_check_evidence_paths` / `_feature_label` 读点、`FINGERPRINT_EXCLUDES` 改路径段匹配）与 `skills/_shared/tests/test_worktree_merge_check.py`。
- 入口：`deploy/deploy.sh`（6 处证据落点模板 + `iter_dir()`）、`deploy/tests/entry-contract.test.sh`。
- skill：`and-feature-qualify` / `and-feature-admit` 的门禁调用句式与指针句（判据仍指针，不复述）。
- 产物：`skills/_shared/templates/dev-notes/` 新增三份、`dev-notes/README.md` 新增。
- 破坏面：旧路径不再被门禁读取；门禁命令行契约变更（`--change` 变可选）。无外部 API、无依赖变更、无应用接口（本仓零工作负载）。

**最后更新**：2026-11-08
**版本**：0.1
