# Tasks

## 1. 契约闭集扩项与编写纪律（规范面）

- [x] 1.1 `skills/_shared/references/lifecycle-object-contract.md` §四（C 表）：`blocked` 合法原因闭集增 `blocked-shell`，语义写「载体被进程占用、可退避重试」，并与 `blocked-env`（环境不可用）/ `blocked-host`（宿主通道缺失）写区分判据。验证：§四 含 `blocked-shell` 且给出「可退避重试」与「环境不可用」的区别句。
- [x] 1.2 同节增编写纪律两条：① 无下一步动作 [必须] 写 `null`，[禁止] 占位符（`-` / `N/A` / 空串）；② `owner` / `lifetime` [必须] 与 A 表同值。含反例禁令：「[禁止] 以表征归一为由改 `evidence` / `state` / `last_action` 语义字段」。验证：§四 含两条纪律与反例禁令原文。

## 2. 门禁常量与用例（TDD 对）

- [x] 2.1 编写测试 `skills/_shared/tests/test_check_lifecycle_object_list.py`：新增三用例——① `blocked: "blocked-shell"` → 绿；② `blocked: "blocked-foo"`（闭集外）→ 红；③ `next_action: "-"` → 仍红（占位符不放宽）。验证：①③ 先于实现跑，① 红（常量未扩）、②③ 符合预期（实测：①初版漏 `state=blocked` 前置导致假红，已改正用例；②以 `blocked 原因非法` 断言防假绿）。
- [x] 2.2 实现代码 `skills/_shared/tests/check_lifecycle_object_list.py`：`BLOCKED_REASONS` 增 `"blocked-shell"`。验证：2.1 三用例全绿（全套 21 passed）。
- [x] 2.3 归一前基线重跑并留痕：`python skills/_shared/tests/check_lifecycle_object_list.py .`，记录 24 处的文件 / 对象 id / 成因分布。验证：输出与 proposal 表的分布一致（22 + 2）——实测 `evidence-reclaim-chain` 22 处（`target-branch-1` owner=machine 1 + `next_action: "-"` 21）、`closeout-gate-consistency` 2 处（`target-branch-1` owner=machine 1 + `local-wt-shell` blocked=blocked-shell 1）。

## 3. 存量数据归一（表征层）

- [x] 3.1 `dev-notes/feature/2026.11.25-evidence-reclaim-chain/lifecycle.json`：`next_action: "-"` → `null` 共 21 处；`feature-branch` 的 `owner: "machine"` → `"repo"` 共 1 处。验证：`json.load` 通过；`Select-String '"next_action": "-"'` 0 命中；该文件 `owner` 取值全部 ∈ A 表。
- [x] 3.2 `dev-notes/feature/2026.11.25-closeout-gate-consistency/lifecycle.json`：`feature-branch` 的 `owner: "machine"` → `"repo"` 共 1 处；`blocked: "blocked-shell"` **保留不改**。验证：该文件仅 owner 一处变更（`git diff --numstat` 行数符合）；`blocked-shell` 仍在。
- [x] 3.3 归一后门禁转绿：`python skills/_shared/tests/check_lifecycle_object_list.py .` rc=0；若仍有红，逐条记因（[禁止] 隐藏或豁免）。验证：rc=0 且输出无 `lifecycle.json#objects` 行。

## 4. 同步与守卫复核

- [x] 4.1 `python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0。验证：三条命令 rc=0（实测 sync 镜像 6 件、副本 0 处不一致、norms advisory 11 条 = master 基线同数，未新增）。

## 5. 文档影响

- [x] 5.1 文档影响分析：本 change 改契约 + 工具 + 存量机器数据，不新增 / 修改 `docs/` 文档；实测 `docs/` 仅 2 处 `lifecycle.json` 引用（`docs/reference/skill-map.md:170`、`docs/user-guide/operator.md:36`），均为「C 表路径 / 权威指针」的通用表述，不受闭集扩项与归一影响；`blocked-shell` 0 命中；**不外溢文档任务**，豁免声明落本节。验证：原「0 命中」断言按实测更正为「2 处通用引用 + 0 处 blocked-shell，均无需改」。

## Workflow follow-up

- 台账 F-159 原证据「docs-restructure 17 处」已过期（该文件现通过），关闭时按本次实测更正证据列（24 处 / 2 文件的分布）。
- 本 change 只落「存量实例处置与闭集口径」；不等同于 `and-feature-qualify` 每轮的门禁解释义务豁免——门禁转绿后该解释义务自然消失。
