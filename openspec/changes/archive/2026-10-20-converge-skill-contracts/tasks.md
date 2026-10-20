# Tasks

## 1. 旧名台账与映射

- [x] 1.1 新增 `norms/retired-names.yaml`，记录 `retired`（old / new / since）与 `allow`（path / reason）两组；验证：`python -c "import yaml,pathlib; yaml.safe_load(pathlib.Path('norms/retired-names.yaml').read_text(encoding='utf-8'))"` 退出 0
- [x] 1.2 为 6 份待改 spec 建立 requirement → references 映射，写入 change 的 `design.md` 或台账注释；验证：6 份 delta 的 40 条 `### Requirement:` 名与对应主 spec 逐一匹配（脚本或 grep 核对）

## 2. 旧名直接清零（26 处）

- [x] 2.1 清根 `AGENTS.md` 2 处（`audit-design-system` → `and-design-system-audit`、`validate-article` → `and-article-validate`）；验证：`git grep -nE '\b(audit-design-system|validate-article)\b' -- AGENTS.md` 无输出
- [x] 2.2 清 `norms/AGENTS-article.md` 1 处与 `docs/architecture/README.md` 1 处（`skills/and-machine/...` → `skills/and-machine-manage/...`）；验证：`git grep` 对应模式无输出
- [x] 2.3 清 `skills/and-article-validate/{engine.py,tests/test_cache.py}` 12 处（只改 docstring 与 fixture 字符串，不改缓存键语义）；验证：`python -m pytest skills/and-article-validate/tests -q` 全绿
- [x] 2.4 清 `skills/and-design-system-audit/references/audit-criteria.md` 4 处与 `skills/and-implementation-audit/references/audit-criteria.md` 3 处；验证：`git grep` 旧名模式在两文件无输出
- [x] 2.5 清 `skills/and-openspec-upstream-audit/references/audit-criteria.md` 2 处与 `lint.py` 1 处；验证：`python skills/and-openspec-upstream-audit/lint.py --help` 退出 0
- [x] 2.6 逐条复核 `retired-names.yaml` 的 `allow`，确认每条有 `reason` 且只覆盖历史教训 / 退役示例；验证：guard 的 allow 校验通过

## 3. 6 份 spec 指针化

> 6 份 delta 已在规划阶段写入 `openspec/changes/converge-skill-contracts/specs/`；本组负责直改主 spec 的 Purpose，并核对 delta 与主 spec 的 requirement 名一致。

- [x] 3.1 `and-design-system-audit`：直改主 spec Purpose 为采用声明与指针；核对 6 条 REMOVED 名一致；验证：`openspec validate converge-skill-contracts --strict` 退出 0
- [x] 3.2 `and-implementation-audit`：同上，核对 7 条；验证：同上
- [x] 3.3 `and-openspec-upstream-audit`：同上，核对 3 条，并删除 Purpose 中「三层上游（愿景/架构/技术方案）」表述；验证：`git grep -n '三层上游' -- openspec/specs/and-openspec-upstream-audit/spec.md` 无输出
- [x] 3.4 `and-norm-audit`：同上，核对 9 条；验证：`openspec validate converge-skill-contracts --strict` 退出 0
- [x] 3.5 `and-article-validate`：同上，核对 9 条；验证：同上
- [x] 3.6 `and-env-ready`：同上，核对 6 条，并删除 Purpose 中 `and-doctor` 旧名；验证：`git grep -n 'and-doctor' -- openspec/specs/and-env-ready/spec.md` 无输出

## 4. 守卫与单测

- [x] 4.1 实现 `skills/_shared/tests/check_skill_contracts.py`：五面一致性、旧名扫描、指针式检查，并显式跳过 `and-version-release` 占位与 `_shared` 非 skill；验证：脚本在临时 fixture 上运行并输出 `0 处命中`
- [x] 4.2 新增 `skills/_shared/tests/test_check_skill_contracts.py`：覆盖 clean / 旧名命中 / allow 豁免 / 非指针 spec / 五面不一致 / 占位跳过六类 fixture；验证：`python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` 全绿
- [x] 4.3 在根 `AGENTS.md` §六 的检查器声明处登记 `check_skill_contracts.py`；验证：`python skills/_shared/tests/check_norms.py` 退出 0（声明格式与既有检查器一致）
- [x] 4.4 将 guard 接入 `_shared` 测试套件（pytest 收集或 `check_*` 约定）；验证：`python -m pytest skills/_shared/tests -q` 全绿

## 5. 集成验证

- [x] 5.1 跑 change 校验：`openspec validate converge-skill-contracts --strict` 退出 0
- [x] 5.2 跑测试套件：`python -m pytest skills/_shared/tests skills/and-article-validate/tests -q` 全绿
- [x] 5.3 跑 `and update` 刷新 `.opencode/` 副本（源仓库跳过 AGENTS.md，`agentsMdSha256` 按设计保持 null）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 输出 `0 处不一致`，manifest faces 与 `.opencode` 副本一致
- [x] 5.4 归档前旧名扫描：活跃面（排除 `openspec/changes/**`、`dev-notes/**`、`articles/**`、allow 清单）除 3 份待归档 spec 的 4 行外旧名命中为 0；4 行分别位于 `and-design-system-audit` 2 行、`and-implementation-audit` 1 行、`and-norm-audit` 1 行，随 delta 归档消失；验证：`python skills/_shared/tests/check_skill_contracts.py` 输出五面 0 / 指针式 0 / 旧名 4
- [x] 5.5 记录测试计划与证据落点（`dev-notes/test-plans/converge-skill-contracts/`、`dev-notes/test-reports/converge-skill-contracts/`）；验证：两份目录存在且内容引用本次命令与结果

## Workflow follow-up

- 按 `and-feature-qualify` 产出分层测试证据并推送分支。
- 按 `and-feature-admit` 归档本 change（6 份 delta 合并进主 spec）。
- 归档后复跑 `python skills/_shared/tests/check_skill_contracts.py`，确认 6 份 spec 的旧名与指针式检查全绿。
