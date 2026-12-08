# Tasks

## 1. 前置与基线

- [x] 1.1 确认 master 无并发台账写入：`git -C ../../../ status --porcelain` 只剩既知本地改动、`git -C ../../../ log --since="10.minutes" --grep="docs(ledger)" --oneline` 为空或已与在跑会话确认错峰；验证：两条命令输出记录进 change 附注。
- [x] 1.2 记录迁移基线：`git -C ../../../ rev-parse HEAD` 与四册投影当前 sha256；验证：哈希与 `git -C ../../../ log -1 --format=%h` 一致。

## 2. master 侧迁移提交（代码 + 投影）

- [x] 2.1 改写 F 册 `doc_header` 单写者行：`aind-feature-qualify` → 「收口 skill」，`aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard` → 「准入 / 看护 / 废弃 skill」；验证：`grep -n "aind-feature-qualify\|aind-workitem-grade" skills/_shared/scripts/ledger/ledger.py` 零命中（F 段）。
- [x] 2.2 改写 T 册 `doc_header`：去掉 `aind-workitem-grade`，改为「定级能力不适用」；验证：同上 grep 零命中，且该句仍表达「T 不参与定级、不进 dispatch-plan 候选」。
- [x] 2.3 在 `LEDGER_TEMPLATES` 常量注释补「`doc_header` [禁止] 写 skill 名」注记并点名本 change；验证：`grep -n "doc_header.*禁止.*skill" skills/_shared/scripts/ledger/ledger.py` 命中 1 行。
- [x] 2.4 同步 `.dsh/skills/` 镜像（优先 `python skills/_shared/local_copy_sync.py`，不可用则手工等值拷贝）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。
- [x] 2.5 `python skills/_shared/scripts/ledger/ledger.py render` 重渲染四册投影；验证：`git -C ../../../ diff --stat dev-notes/issues.md dev-notes/backlog.md dev-notes/milestones.md dev-notes/tasks.md` 仅 4 文件、每文件仅文档头两行措辞变化（行数不变）。
- [x] 2.6 跑台账全册与旧名守卫：`python skills/_shared/scripts/ledger/ledger.py precommit` 与 `python skills/_shared/tests/check_skill_contracts.py`；验证：两条均 rc=0、无 findings。
- [x] 2.7 master 侧独立提交并推送：`git -C ../../../ add` 上述文件后提交消息含 `(change deembed-ledger-doc-header-names)`；验证：`git -C ../../../ log -1 --format=%s` 含 change 名，`git -C ../../../ rev-list --count @{upstream}..HEAD` = 0。

## 3. 守卫测试与镜像

- [x] 3.1 新增 `skills/_shared/tests/test_ledger_doc_header.py`：import `ledger`，对 `LEDGER_TEMPLATES` 四份 `doc_header` 断言不含任一 skill 名（名单 = `skills/` 下含 `SKILL.md` 的目录名 ∪ `norms/core/retired-names.yaml` 的 `old` 值，token 边界匹配）；验证：`pytest skills/_shared/tests/test_ledger_doc_header.py -q` 通过。
- [x] 3.2 反向验证守卫有效：临时把 `aind-env-tidy` 塞回 F 册 `doc_header` → 测试必须红；回退后再跑必须绿。验证：记录红/绿两段输出。
- [x] 3.3 同步 `.dsh/skills/_shared/tests/` 镜像；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0 且两处测试文件内容一致。
- [x] 3.4 在 change 附注记录 2.7 的提交哈希与四册投影新 sha256；验证：哈希与 `git -C ../../../ log -1 --format=%h` 一致、sha256 与文件实算一致。

## 4. 集成复核

- [x] 4.1 分支 rebase 到 2.7 的 master 提交；验证：`git diff master...HEAD --stat` 仅含 `openspec/changes/deembed-ledger-doc-header-names/**`、`skills/_shared/tests/test_ledger_doc_header.py` 与 `.dsh` 镜像，无 `ledger.py` / `dev-notes/*.md`。
- [x] 4.2 复核三条守卫全绿：`python skills/_shared/scripts/ledger/ledger.py precommit`、`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/worktree_merge_check.py --dir . --profile delivery`；验证：前两条 rc=0，末条 `ledger_conflict` 为空（`allowed=true` 需本轮 qualify 补齐迭代三件套与分层测试证据后才成立，本阶段口径为「无台账冲突」）。
- [x] 4.3 跑 `skills/_shared/tests/` 全量 pytest；验证：rc=0，无新增失败（对既有 flaky 记因不阻断，须写明用例名）。

## Workflow follow-up

- 准出 / 准入走项目流程（`aind-feature-qualify` / `aind-feature-admit`），准入报告引用 2.7 的 master 提交哈希。
- 若 Open Question（把禁写条款升格进 `ledger-standards`）被采纳，另立规范面 change，不并入本条。

## 执行记录（附注）

> 由 apply 阶段写入，记录实测值、与计划的偏差及记因。

### 基线与迁移提交

| 项 | 值 |
|---|---|
| 迁移基线 | master `9e80904d` |
| 迁移提交 | master `b46b8ec9` `docs(ledger): deembed doc header skill names (change deembed-ledger-doc-header-names)` |
| 推送状态 | `git rev-list --count @{upstream}..HEAD` = 0 |
| 迁移改动面 | 4 文件 / +12 −6：`skills/_shared/scripts/ledger/ledger.py`、`.dsh/skills/_shared/scripts/ledger/ledger.py`、`dev-notes/issues.md`、`dev-notes/tasks.md` |

1.1 并发核查：迁移前 master `git status --porcelain` 只剩 `.dsh/.aindops-manifest.json`（cliVersion `0.2.0`→`0.4.0`，与本 change 无关的既知本地改动）；迁移时点前 10 分钟无其他 `docs(ledger)` 提交。

### 四册投影 sha256（迁移后）

| 文件 | sha256 |
|---|---|
| `dev-notes/issues.md` | `6A4E8E167ECE799C84B7A44B0D566FE93DCC11E6E59DE32B55ACFA9E94046645` |
| `dev-notes/backlog.md` | `0657098528EDD06F3C09357FA8904FCAC0F174F12E0D5394B617EB7A0B5EEF6A` |
| `dev-notes/milestones.md` | `34BBC11AA7B811DA5358B38A58034B7E5036EFD465DAEDD9A81243A608ACFF74` |
| `dev-notes/tasks.md` | `E47C3A3DE4BD93C3A22919D1D6718D0B26CA86BD2B6C94B2E0972BFD1629A26F` |

### 偏差与记因

1. **2.5 期望「仅 4 文件」未成立，实际 2 文件**：`backlog.md` / `milestones.md` 文档头原本不含 skill 名，重渲染后字节未变。判为「计划预期写宽、行为正确」，不改代码。
2. **4.2 末条 `allowed=true` 在本阶段不可达**：`worktree_merge_check.py --profile delivery` 对未 qualify 的 feature 分支报 `allowed: false`（缺迭代三件套 / 分层测试证据），但 `ledger_conflict` 为 `None` —— 本 change 要消除的台账冲突已消除。验收口径已按此修正。
3. **守卫未折进 `check_skill_contracts.py`**：按 design 决策作独立 pytest 文件，contracts checker 之外单挂一份守卫，避免把台账模板断言混进 skill 契约检查。

### 守卫与镜像

- 新增 `skills/_shared/tests/test_ledger_doc_header.py`（名单 = `skills/` 下含 `SKILL.md` 的目录名 ∪ `retired-names.yaml` 的 `old` 值，token 边界匹配）。
- 3.1 正向：`pytest skills/_shared/tests/test_ledger_doc_header.py -q` → 2 passed。
- 3.2 反向：临时把 `aind-env-tidy` 塞回 F 册 `doc_header` → 1 failed / 1 passed；回退 → 2 passed。
- 3.3 镜像：`.dsh/skills/_shared/tests/test_ledger_doc_header.py` 与源文件内容一致，两处 sha256 均为 `72AE6216D0869BABED65FF7BF8D43F93D3D0B95B230315162A08DA4BB956C9BE`；`check_skill_copy_sync.py` rc=0。

### 集成复核

- 4.1：分支已 rebase 到 master `b46b8ec9`；`git diff master...HEAD --stat` 仅含 `openspec/changes/deembed-ledger-doc-header-names/**` 与两份守卫测试文件，无 `ledger.py` / `dev-notes/*.md`。
- 4.2：`ledger.py precommit` rc=0；`check_skill_contracts.py` 0 命中；`worktree_merge_check.py --dir . --profile delivery` → `ledger_conflict: None`（`allowed=false` 属 qualify 前常态，见偏差 2）。
- 4.3：`pytest skills/_shared/tests -q` → `799 passed`（rc=0），无新增失败。

### 并发提示（交接给后续批次）

- 本批 C 与 A / B 曾同跑同一 master worktree，实际违反了台账单写者假设：期间发生事件 JSON 目录被并发清理、`git index.lock` 争用（`F-181` append 首次 `rolled_back`，清锁后重试成功且无重复/半提交）。已在批次 C 派发报告记因，建议 dispatch 阶段加在途批次检测。
