# Tasks

## 1. 迭代身份锚

- [x] 1.1 文档：建 `dev-notes/feature/2026.11.23-converge-fingerprint-exclude-face/README.md`，页脚身份锚 `**批次**`（`2026.11.23-converge-fingerprint-exclude-face`）与 `**change 清单**`（声明本批唯一 change `converge-fingerprint-exclude-face`，判据 `norms/AGENTS-docs.md` §1.8）；验证：README 页脚含两键且清单含本 change 名

## 2. 排除面默认值单源与记账面出树（design D1/D2/D3）

- [x] 2.1 编写测试：`skills/_shared/tests/test_worktree_merge_check.py` 增两组用例——① parity：`norms/agents-defaults.yaml` 的 `fingerprint.excludes` 解析成功时与 `FINGERPRINT_EXCLUDES` 逐段相等；② 排除行为：临时 git 树内改 `tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md` 指纹不变，改 `skills/` / `norms/` 下文件指纹必变；验证：新增用例先跑出失败断言（TDD 红）
- [x] 2.2 实现代码：`norms/agents-defaults.yaml` 增 `fingerprint:` 段（`excludes:` 九段全量：原五段 + `tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md`）；`worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 改为从仓库根默认值文件读取 + 缺文件 / 缺段 / 解析失败时脚本内置兜底同值（`ledger.py` priority 段先例），`:330-340` 注释块按 design D1 更新段语义注记并记 deferred 政策已触发（F-93 / F-79）；验证：2.1 两组用例转绿，无 `norms/` 的临时树走兜底行为与现状一致
- [x] 2.3 文档更新：`norms/AGENTS-test.md` §3.2「代码指纹」条按 design D3 改写——排除段闭集指针指向 `agents-defaults.yaml` `fingerprint.excludes`、语义判据（记账面与交付内容出树 / 被测与一致性面计入）、三件套保持计入原文锚保留，删除「`docs/` 保持计入」过时句，页脚修订号递增；验证：`python skills/_shared/tests/check_norms.py` rc=0

## 3. 回归与集成（design D4/D5）

- [x] 3.1 全量回归：跑 `python skills/_shared/tests/test_worktree_merge_check.py` 与 `check_norms.py` / `check_contracts.py` / `check_skill_contracts.py`；验证：全部 rc=0
- [x] 3.2 集成判定：以本树为样例跑一次 `worktree_merge_check.py judge`；验证：结果含明确三态（`comparable` 或 `incomparable`）、`bootstrap.required=true`（diff 触碰门禁规则文件集）且双指纹字段可读，无「证据缺失」误报
- [x] 3.3 文档 + 实现（准出中经人裁决补入，design D6 / F-02 前置）：`deploy/deploy.sh` `iter_dir()` 兼容声明制——页脚无 `**分支**` 行 + 目录名唯一命中放行，多候选无行歧义 / 声明不符 fail-closed；`bash -n deploy/deploy.sh` rc=0 + 目标机 unit 取证放行；proposal Impact 补入口触碰行

## Workflow follow-up

- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动，禁止写入任务行）。
- 合并后由 master 侧复核 bootstrap 双指纹判定结论（`gate-rubric.md` §五 / `verify-standards.md` 义务）。
- 归档本 change 时按准入归口关闭台账 F-93 / F-79（`and-feature-admit` 归档阶段承接反查）。
