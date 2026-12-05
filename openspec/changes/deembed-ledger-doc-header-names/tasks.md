# Tasks

## 1. 前置与基线

- [ ] 1.1 确认 master 无并发台账写入：`git -C ../../../ status --porcelain` 只剩既知本地改动、`git -C ../../../ log --since="10.minutes" --grep="docs(ledger)" --oneline` 为空或已与在跑会话确认错峰；验证：两条命令输出记录进 change 附注。
- [ ] 1.2 记录迁移基线：`git -C ../../../ rev-parse HEAD` 与四册投影当前 sha256；验证：哈希与 `git -C ../../../ log -1 --format=%h` 一致。

## 2. master 侧迁移提交（代码 + 投影）

- [ ] 2.1 改写 F 册 `doc_header` 单写者行：`aind-feature-qualify` → 「收口 skill」，`aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard` → 「准入 / 看护 / 废弃 skill」；验证：`grep -n "aind-feature-qualify\|aind-workitem-grade" skills/_shared/scripts/ledger/ledger.py` 零命中（F 段）。
- [ ] 2.2 改写 T 册 `doc_header`：去掉 `aind-workitem-grade`，改为「定级能力不适用」；验证：同上 grep 零命中，且该句仍表达「T 不参与定级、不进 dispatch-plan 候选」。
- [ ] 2.3 在 `LEDGER_TEMPLATES` 常量注释补「`doc_header` [禁止] 写 skill 名」注记并点名本 change；验证：`grep -n "doc_header.*禁止.*skill" skills/_shared/scripts/ledger/ledger.py` 命中 1 行。
- [ ] 2.4 同步 `.dsh/skills/` 镜像（优先 `python skills/_shared/local_copy_sync.py`，不可用则手工等值拷贝）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。
- [ ] 2.5 `python skills/_shared/scripts/ledger/ledger.py render` 重渲染四册投影；验证：`git -C ../../../ diff --stat dev-notes/issues.md dev-notes/backlog.md dev-notes/milestones.md dev-notes/tasks.md` 仅 4 文件、每文件仅文档头两行措辞变化（行数不变）。
- [ ] 2.6 跑台账全册与旧名守卫：`python skills/_shared/scripts/ledger/ledger.py precommit` 与 `python skills/_shared/tests/check_skill_contracts.py`；验证：两条均 rc=0、无 findings。
- [ ] 2.7 master 侧独立提交并推送：`git -C ../../../ add` 上述文件后提交消息含 `(change deembed-ledger-doc-header-names)`；验证：`git -C ../../../ log -1 --format=%s` 含 change 名，`git -C ../../../ rev-list --count @{upstream}..HEAD` = 0。

## 3. 守卫测试与镜像

- [ ] 3.1 新增 `skills/_shared/tests/test_ledger_doc_header.py`：import `ledger`，对 `LEDGER_TEMPLATES` 四份 `doc_header` 断言不含任一 skill 名（名单 = `skills/` 下含 `SKILL.md` 的目录名 ∪ `norms/core/retired-names.yaml` 的 `old` 值，token 边界匹配）；验证：`pytest skills/_shared/tests/test_ledger_doc_header.py -q` 通过。
- [ ] 3.2 反向验证守卫有效：临时把 `aind-env-tidy` 塞回 F 册 `doc_header` → 测试必须红；回退后再跑必须绿。验证：记录红/绿两段输出。
- [ ] 3.3 同步 `.dsh/skills/_shared/tests/` 镜像；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0 且两处测试文件内容一致。
- [ ] 3.4 在 change 附注记录 2.7 的提交哈希与四册投影新 sha256；验证：哈希与 `git -C ../../../ log -1 --format=%h` 一致、sha256 与文件实算一致。

## 4. 集成复核

- [ ] 4.1 分支 rebase 到 2.7 的 master 提交；验证：`git diff master...HEAD --stat` 仅含 `openspec/changes/deembed-ledger-doc-header-names/**`、`skills/_shared/tests/test_ledger_doc_header.py` 与 `.dsh` 镜像，无 `ledger.py` / `dev-notes/*.md`。
- [ ] 4.2 复核三条守卫全绿：`python skills/_shared/scripts/ledger/ledger.py precommit`、`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/worktree_merge_check.py --dir . --profile delivery`；验证：前两条 rc=0，末条输出 `allowed` 为 true 且 `ledger_conflict` 为空。
- [ ] 4.3 跑 `skills/_shared/tests/` 全量 pytest；验证：rc=0，无新增失败（对既有 flaky 记因不阻断，须写明用例名）。

## Workflow follow-up

- 准出 / 准入走项目流程（`aind-feature-qualify` / `aind-feature-admit`），准入报告引用 2.7 的 master 提交哈希。
- 若 Open Question（把禁写条款升格进 `ledger-standards`）被采纳，另立规范面 change，不并入本条。
