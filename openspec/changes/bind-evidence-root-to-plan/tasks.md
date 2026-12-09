# Tasks

## 1. 修既有红（前置，必须先绿）

- [x] 1.1 改 `norms/core/AGENTS-glossary.md:63`：命名史注记中的裸 `roadmap` 改为「英文旧名见 `norms/core/retired-names.yaml`」，保留中文旧词「里程表」与 change 名 `add-workitem-roadmap-model`（连字符前缀不命中边界正则）。验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0（当前基线 rc=1 → 转绿），且旧名扫描 0 处命中。
- [x] 1.2 同款改写 `skills/aind-workitem-register/references/ledger-standards.md:51`，并同步 `.dsh/skills/aind-workitem-register/references/ledger-standards.md`。验证：`check_skill_contracts.py` rc=0；`check_skill_copy_sync.py` 0 处不一致。

## 2. 六检查器声明（先测后实现）

- [x] 2.1 用例先行：`deploy/tests/entry-contract.test.sh` 增「`deploy/project.yaml` 的 `static_checks` 可解析为六项、每项含 `name`/`cmd`/`unit`、`unit` 均在 `test_units`」断言。验证：声明未加时该用例按预期红（记录失败原因）。
- [x] 2.2 改 `deploy/project.yaml` 增六项：`check-norms`（`python3 skills/_shared/tests/check_norms.py .`）/ `check-norm-map` / `check-core-snapshot` / `check-skill-contracts` / `check-docs` / `check-skill-copy-sync`，`unit` 统一 `aindops`，形状合规（两空格列表、四空格键、无锚点 / 流式 / 折叠）。验证：2.1 转绿（目标机 `entry-contract.test.sh` pass=395 / fail=0）；`static_checks_for` 输出 7 行（shell-syntax + 六检查器，含 `check-norms` 的 `.` 参数）。
- [x] 2.3 目标机跑 `test --layer static`（同步路径），产出 7 份 `checks/<name>.json`。验证：七份证据均含 `code_fingerprint` 且与当前树一致（`1003020f`）；`worktree_merge_check.py --dir . --ref HEAD` 的 `per_check` 七项全 `pass`。
- [x] 2.4 阻断用例（落 `skills/_shared/tests/test_worktree_merge_check.py` 的静态检查夹具——门禁四态属 gate 单测域，不入 entry-contract.test.sh）：六项批量声明下缺一份证据 → 该项 `not_executed` 且阻断、其余仍 `pass`；单检查 `rc≠0` → `fail` 且 `reasons` 点名。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q -k static` 11 passed。

## 3. e2e 取证补全（先测后实现）

- [x] 3.1 用例先行：`deploy/tests/entry-contract.test.sh` 增「e2e `summary.json` 含 `timing` 与 `steps`，`steps` 键覆盖 build / up / check / smoke / recycle / recycle_reentry / entry-contract」断言。验证：实现前该用例红。
- [x] 3.2 实现：`deploy/deploy.sh` e2e 分支取 `submit_ts` / `terminal_ts` 并设 `EVIDENCE_TIMING_JSON`；`e2e_step` 记录逐动词 rc 到 `E2E_STEPS`；`evidence_emit` 增可选第 10 参 `steps_json` 写 `summary["steps"]`（既有 9 参调用不变）。验证：3.1 转绿；目标机真实 e2e run 的 `summary.json`：`status=pass`、`timing.terminal_elapsed=191`、`steps` 七键（build / up / check / smoke / recycle / recycle_reentry / entry-contract）全 0，`counts.cases=1` 口径不变。
- [x] 3.3 桩模式覆盖：桩 kubectl 下 e2e 走桩路径，`steps` 全为 0 且 JSON 可解析。验证：目标机 (12-a) 断言通过（`steps` 六核心动词全 0、契约守卫模式下 entry-contract 步截断）。

## 4. 规范与旧计划注记

- [x] 4.1 改 `norms/flow/AGENTS-test-flow.md`：§1.1 团队增量增「通过标准以证据根可寻址判据陈述」一条（层 × 单位 × 计数 / `checks/<name>` rc / 阈值；计划与执行偏离走偏差记账 + 追加更正注记，不改正文）；§1.2 增一句「e2e 步骤事实记入 `summary.json` 的 `steps`，[禁止] 为零消费者的日志类原始件开口」。验证：`check_norms.py .` rc=0（errors=0 / warnings 11 = 基线）；两条关键句可检出；留档闭集清单未变。
- [x] 4.2 在 `dev-notes/feature/2026.11.26-align-norm-four-layers/test-plan.md` 的 systest（`:30`）与 e2e（`:31`）通过标准后各追加一行 `> 更正（2026-12-09）：…`（说明层位 / 内容口径与实际执行不符、实际取证路径、新口径指针）。验证：两行注记存在；`git diff` 对该文件仅新增 4 行（两空行 + 两注记），正文无改动。

## 5. 集成校验

- [x] 5.1 全量守卫：`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_contracts` / `check_docs` / `check_skill_copy_sync` 逐个 rc=0；目标机 `bash deploy/tests/entry-contract.test.sh` 全绿（pass=395 / fail=0 / skip=0）；`worktree_merge_check.py --dir . --ref HEAD` 的 `per_check` 七项全 `pass`；`python -m pytest skills/_shared/tests -q` 891 passed；`openspec validate bind-evidence-root-to-plan` 通过。验证：输出已贴入本轮记录。

## Workflow follow-up

- 归档后由 `aind-feature-admit` 按承接反查关闭台账 F-167 / F-168。
- `static_checks` 六项落 master 后，所有在途 worktree 同步即继承硬门禁；首个受影响的轮次在准出报告「实施发现 + 去向」记一行，提醒其余批次补产 `checks/*.json`。
