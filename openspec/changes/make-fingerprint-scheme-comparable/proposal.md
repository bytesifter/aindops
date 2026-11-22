# Proposal：指纹口径可观测 + 判定器绑 HEAD（门禁自指解锁）

## Why

门禁的「因」不可观测：`fp(engine, tree) = sha256(tree \ excludes(engine))` 只记录结果哈希，不记录**口径**（排除面元组 + 算法 id）。由此产生四个子缺陷，全部可在台账内追溯：

- **不可比被压成「缺失 / 过期」**：跨引擎版本的两份证据，口径不同却按等值比较失败，报错只说「期望指纹 X 缺失」，事后无法区分「没跑」与「跑了但不可比」（F-139）。
- **改门禁的 change 无法准入（结构性自指）**：gate-changing change 在旧口径下恒被判证据过期；本仓实测三值 `901f4ce` / `a2cdfab` / `e4daaf0` 即此现象（F-139 证据列；`dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/test-reports/qualify-report.md`「已知缺陷记录」）。
- **判定器身份不可审计**：判定逻辑与 `FINGERPRINT_EXCLUDES` 随执行脚本从工作区加载，未提交地改 `judge` 分支即可改判决且不留痕；`ref="HEAD"` 只绑树、不绑规则（F-67）。
- **同一分支两套读取口径**：`docs_triad_multi` 已按 `ref` 读三件套，形态却仍走工作树文件系统——`--ref master` 与工作树直读结论不同，`--ref` 模式下纯文档迭代被误判「三件套缺失」而从严阻断（F-109）。
- **窗口内任务无落点**：准出门禁第 3 项「change 完整性」只按「apply 未完成 = 停 / archive 阶段 = 放行」二分，准出窗口内才可完成的动作与跨域交接任务无类别，每轮准出在门禁停一次交人临场发明处置（F-81）。

这五条同族且同文件（`skills/_shared/worktree_merge_check.py`），一次改完才能让「改门禁的 change」通过门禁本身。

## What Changes

- **证据 schema 增口径**：`summary.json` 增 `fingerprint_scheme` = 规范哈希(排除面元组 + 算法 id)；`evidence-contract` 同步字段与判据。
- **门禁比较增第三态**：`comparable` / `incomparable` / `missing`；不可比时打印双方 `(scheme, fp 前 7 位)`，`[禁止]` 记「未执行」；旧证据（无 scheme）归 `missing` 而非 `incomparable`。
- **gate-changing change 的 bootstrap 通道**：按分支口径判一次 + 双指纹留痕；合并后 master 侧重取复核（自指解锁的唯一出口）。
- **判定器绑定 HEAD**：判定器启动期校验自身 blob ≡ `git show HEAD:…`；`deploy.sh` 的 import 路径同守卫；不等即 fail-closed 并打印差异。
- **迭代形态读取 ref 化**：补 `read_iter_form_at(dirpath, iteration, ref)`（复用既有 `_read_at`），`read_iter_form` 降为 `ref="HEAD"` 包装，`_pure_exempt_now` / `_pure_doc_exempt_now` 一并切 at 版。
- **门禁第 3 项增窗口类**：`gate-rubric` 增「窗口内任务 / 跨域交接」类；类别由 tasks 显式标注或引擎派生（触碰目标机 / 机器域即跨域）；窗口内 → 放行并记「本轮窗口内闭环」，跨域 → 记 `not_executed` + 交接留痕；`verify-standards` 同步。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改门禁引擎与判定入口，属实现面，无 spec 级行为声明）。

### Modified Capabilities

- 无。

## Impact

- **代码**：`skills/_shared/worktree_merge_check.py`（`fingerprint_scheme` / `compare_evidence_fingerprint` / `resolve_evidence` / `_evidence_result` / `checks_status` / `layer_status` / `_absent_reason` / `engine_self_check` / `bootstrap_state` / `read_iter_form_at` / `completeness_verdict` / `task_categories`）；`deploy/deploy.sh`（新增 `fp_scheme()` 与 `_scheme_compute()`，`evidence_emit` / `evidence_emit_check` 写入口径字段）。
- **标准**：`skills/_shared/references/evidence-contract.md`（字段 + 三态）、`gate-rubric.md`（判定器身份 / 三态 finding / bootstrap 处置 / 窗口类）、`skills/and-feature-qualify/references/verify-standards.md`（bootstrap 与窗口类义务）。`gate-contract.md` 属 `worktree_gate.py` 契约，不改。
- **连带**：`docs/reference/skill-map.md:157` 既有旧名命中 1 行（`check_skill_contracts.py` 既有红）随本 change 转绿——scope 微增，已在收尾记录。
- **测试**：`skills/_shared/tests/test_worktree_merge_check.py`（补口径 / 三态 / 判定器自校验 / bootstrap / ref 形态 / 窗口类用例）。
- **产物**：`dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/bootstrap-judgement.json`（双指纹演示件）。
- **台账**：F-139、F-67、F-109、F-81（本批已锁定，承接 `2026.11.22-skill-evidence-engine`）。
- **风险**：本 change 自身是 gate-changing change——必须先落 bootstrap 再用它准出，顺序反了会被自己的门禁拦死。
