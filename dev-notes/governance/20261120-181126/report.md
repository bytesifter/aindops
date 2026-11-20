# 集成收口报告 20261120-181126

- 时间：2026-11-20 18:11:26
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 2 个分支（`align-release-version-line` / `batch-dispatch-and-ledger-close`），无未合并对象；归档 2 个 change。
- 收口提交与发布：T1 结构提交已提交并推送；本报告随 T1 报告骨架提交推送；T2 集成验证四层全绿（unit 537+115 / systest 29 / e2e 1），证据 21 件回传入库。
- 需要你处理 / 异常：本地工作树 2 棵保留（`temp/` 共 18 件不可还原内容，`blocked-human`，交 `and-feature-discard` 逐对象授权）；内容面 norm 审计两分支各报 fail（确证项已记账，待台账登记）。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| `feature/align-release-version-line` | `2026.11.20-align-release-version-line` | `align-release-version-line` | unit/systest/e2e 全 `not_needed`（各带非空理由）；声明面静态检查 `shell-syntax` pass | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（引擎 `allowed=true`、`reasons=[]`；评估器 `allow`；任务 15/15） | 已合并（`--no-ff`，`59f78f21`，形态 ok） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `da13e180`） |
| `feature/batch-dispatch-and-ledger-close` | `2026.11.20-batch-dispatch-and-ledger-close` | `batch-dispatch-and-ledger-close` | unit `needed`（2 单位 pass）；systest/e2e `not_needed`（带理由）；`shell-syntax` pass | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（引擎 `allowed=true`、`reasons=[]`；评估器 `allow`；任务 21/21） | 已合并（`--no-ff`，`b0b74929`，形态 ok） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `66a3fd67`） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 `norms/AGENTS-docs.md` §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定。两迭代均未声明纯文档豁免（`pure_doc.review=not_declared`），三件套照常判定。
- 证据寻址：`align` 的 `evidence_source={}`（三层 `skipped`，静态检查 `latest/checks/shell-syntax.json` 指纹 `88d90798`）；`batch` 的 `evidence_source={unit/andops, unit/cli}`，指纹 `f9ebd43`，两份 `summary.json` 的 `status=pass`、`carrier=shared-runner`、计数桶齐全。
- `machine_pinning`：两分支均为 `items=[]`、`exempted_changes=[]`（advisory 无条目，不入未合并原因）。
- 合并前 `worktree_merge_form.py` 均 `pending`；合并后均 `verdict=ok`（记录 `merge_sha` 如上表）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| `2026.11.20-align-release-version-line` | R-1→D1、R-2→D2、R-3→D5、R-4→D3/D6、R-5→D3/D4、R-6→D6；needed 层为空（三层 `not_needed`），通过标准落静态守卫与 tag 核对 | 对齐 | `requirements.md` 判据摘要与 `design.md` 决策逐条可映射；`test-plan.md` 覆盖映射覆盖 R-1..R-6 |
| `2026.11.20-batch-dispatch-and-ledger-close` | R-1/R-2→D1/D2→unit 批次取数与校验用例；R-3→D3→`derive_in_flight` 四态；R-4→D4→两 checker 三段断言；R-5/R-6→D5/D6→skill 标准面；R-7→D7→`refs/heads` 断言；R-8→§六口径→norms 检查 | 对齐 | 八项需求均有对应决策与验证通道；文本面需求以一致性核对 + 守卫替代 unit 覆盖，已在 `test-plan.md` 覆盖取舍中声明 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| `align-release-version-line` | 过（三层 `not_needed` + 静态 shell-syntax pass） | 已归档为 `2026-11-20-align-release-version-line` | 不适用（`.openspec.yaml` 声明 `skip_specs`，零 delta） | 是（T1 结构提交） |
| `batch-dispatch-and-ledger-close` | 过（unit needed 2 单位 pass + 静态 shell-syntax pass） | 已归档为 `2026-11-20-batch-dispatch-and-ledger-close` | 不适用（`.openspec.yaml` 声明 `skip_specs`，零 delta） | 是（T1 结构提交） |

- 归档资格在合并后重判：两 change 均 `openspec list` 报 `✓ Complete`，关联分支已合并；`openspec archive` 原生 validate 通过（`openspec validate --strict` 亦 valid）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: align-release-version-line + batch-dispatch-and-ledger-close master 收口` | 成功 | T1 结构提交：两个合并节点 + 归档移动 + 两迭代 C 表 admit 更新 |
| M | `docs(admit): 集成收口报告骨架 20261120-181126` | 成功 | T1 报告骨架提交；T2 只填空与追加 |

- 收口判定：提交仅限本轮产物（归档移动 + 两迭代 `lifecycle.json` + 本报告）；`HEAD` 领先 `origin/master` → 发布。发布与提交解耦判定。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零工作负载、零镜像）；`up --env test --branch master` 幂等建 ns `andops-master`；e2e 末尾 `recycle` 自闭环，复核无 ns / 无 Job |
| unit | 已执行 | andops 537/537 pass；cli 117 例（115 passed / 2 skipped / 0 failed）；`carrier=shared-runner` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass（suite 最长 95s，worker 1） |
| e2e | 已执行 | 1/1 pass（`build → up → check → smoke → recycle ×2` + 入口契约校验） |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行（镜像从推送的代码构建）；失败不阻断收口，仅出报告驱动新迭代。
- T2 执行面：隔离 detached 工作树 `~/.andops/worktrees/andops/master-t2-20261120-181126` @ `origin/master` `619fa63c`；显式 `EV_ROOT=<树>/dev-notes/governance/20261120-181126/evidence`、`EV_LATEST=.`（一轮一证据目录）；全层同一指纹 `db15f797`。
- T2 序列：ensure-ready（`check --env test` rc=0）→ unit（`test --layer unit --async` ×2 → `wait --job` → `test --collect`）→ static（同步 `shell-syntax` rc=0）→ `build` → `up` → systest（async → wait → collect）→ e2e（同步，[禁止] async）。判定只读 `summary.json`，不以 wait 退出码作结论。
- 收证回传（与 qualify 同强度）：21 件 `evidence/**`（含 `runs/` 4 批）回传入库；验收 ① 文件名集合 21/21 相等 ② 逐件 sha256 相等 21/21 ③ 证据移出后 T2 树 `git status --porcelain -uall` = 0 行。T2 树在证据收齐后 `git worktree remove` rc=0（无 `--force`）→ 注册 0 + `DIR_GONE`。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| — | 无（按 `delivery` 全层执行，不继承 feature 计划表态） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`；复跑时刻 2026-11-20 19:33:45 |
| `check_norms.py` | rc=0 | errors=0 / warnings=0（入参 `.`；`norms` 形式会因参数错位报 22 errors，已作审计 finding 登记）；复跑时刻 2026-11-20 19:33:45 |

## 生命周期对象清单

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| iteration-docs | iteration-docs | dev-notes/feature/2026.11.20-align-release-version-line/ | durable | repo | admit | promoted | promote | null | 三件套 + 一致性核对 + 证据面 + 本文件随 merge 59f78f21 入 master | null | null | null |
| active-change-1 | active-change | align-release-version-line | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-20-align-release-version-line/`（tasks 15/15，`openspec validate --strict` valid） | null | null | null |
| feature-branch | feature-branch | feature/align-release-version-line | ephemeral | repo | admit | blocked | reclaim | reclaim | 本地分支保留：所属本地工作树因 `temp/` 1 件不可还原内容保留（blocked-human）；远端 ref 已删 | blocked-human | null | null |
| remote-ref | remote-ref | origin/feature/align-release-version-line | ephemeral | repo | admit | reclaimed | reclaim | null | `git push origin --delete` → `[deleted]`；`ls-remote --heads` 无该 ref；尖端 SHA da13e180…（还原唯一线索） | null | null | null |
| local-wt | local-worktree | D:/code/andops/.agents/worktrees/align-release-version-line | ephemeral | repo | admit | blocked | reclaim | reclaim | 保留：gitignored `temp/guard-align-release-version-line-20261120.txt`（7415 B）无 blob-reachable / same-path-equal 证据（判据① 未满足）；`__pycache__` 2 目录 10 件按判据① 例外（tracked=0） | blocked-human | null | null |
| target-wt | target-worktree | /root/.andops/worktrees/andops/feature/align-release-version-line | ephemeral | machine | admit | reclaimed | reclaim | null | `git worktree remove` rc=0（无 --force）→ 注册消失 + `DIR_GONE` | null | null | null |
| k8s-ns | k8s-ns | andops-feature-align-release-version-line | ephemeral | machine | admit | reclaimed | reclaim | null | 入口 `recycle --env test --branch feature/align-release-version-line --json` → `{"state":"reclaimed","rc":0}`（删除并复核消失） | null | null | null |
| job-static-1 | job | andops-static-shell-syntax（本轮 static 层 Job） | ephemeral | machine | qualify | reclaimed | collect | null | 入口 `test --collect` 后即清；`kubectl get job -A` 无残留（句柄与指纹见 latest/checks/shell-syntax.json） | null | null | null |
| test-evidence | test-evidence | dev-notes/feature/2026.11.20-align-release-version-line/test-reports/ | durable | repo | admit | promoted | promote | null | `latest/checks/shell-syntax.json`（rc=0，指纹 88d90798）+ runs 原件，随分支入 master | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops | ephemeral | machine | qualify | not_applicable | null | null | 零工作负载：生产镜像清单为空，build 无镜像产出 | null | 零工作负载（空镜像清单） | policy |
| release-tag-1 | release-artifact | 1.0.0 | released | machine | admit | kept | release | null | annotated tag `1.0.0`；peeled commit 与原旧名提交一致；产品 tag 无 `v` 前缀，与 `norms/AGENTS-project.md` §5.3 的 `v<主>.<次>.<补>` 文本待对齐（内容面审计 finding，见集成收口报告） | null | null | null |
| release-tag-2 | release-artifact | 1.1.0 | released | machine | admit | kept | release | null | annotated tag `1.1.0`；peeled commit 与原旧名提交一致；产品 tag 无 `v` 前缀，与 `norms/AGENTS-project.md` §5.3 的 `v<主>.<次>.<补>` 文本待对齐（内容面审计 finding，见集成收口报告） | null | null | null |
| release-tag-3 | release-artifact | 1.2.0 | released | machine | admit | kept | release | null | annotated tag `1.2.0`；peeled commit 与原旧名提交一致；产品 tag 无 `v` 前缀，与 `norms/AGENTS-project.md` §5.3 的 `v<主>.<次>.<补>` 文本待对齐（内容面审计 finding，见集成收口报告） | null | null | null |
| archived-change-1 | archived-change | 2026-11-20-align-release-version-line | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| source-1 | source | D:/code/andops/.agents/worktrees/align-release-version-line | ephemeral | repo | admit | promoted | promote | null | merge 59f78f21（--no-ff）；`worktree_merge_form` verdict=ok | null | null | null |
| master-commit-1 | master-commit | 59f78f21c7dec045f2ae047dbcdf129571651d0f | durable | repo | admit | created | merge | null | 合并提交（两父：18acd012 + da13e180），形态复核 verdict=ok | null | null | null |
| session-1 | session | session-32d4b823-f637-41d7-84dc-b03711012142 | ephemeral | host | admit | archived | archive-session | null | `archive_session` 已归档（宿主返回已归档 + 检出清理 retained） | null | null | null |
| report-admit | report | dev-notes/governance/20261120-181126/report.md | durable | repo | admit | created | report | null | 本轮集成收口报告（T1 骨架 → T2 填空与追加） | null | null | null |
| t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261120-181126 | ephemeral | machine | admit | reclaimed | reclaim | null | detached @ origin/master 619fa63c；`git worktree remove` rc=0（无 --force）→ 注册 0 + `DIR_GONE`；证据移出后树内 `git status --porcelain -uall` = 0 行 | null | null | null |
| t2-k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | null | e2e 演练末尾 `recycle` 自闭环；复核 `kubectl get ns` → `NO_ANDOPS_NS`；ns 内 Job 查询 `No resources found` | null | null | null |
| t2-job-unit-andops | job | andops-unit-andops-db15f797 | ephemeral | machine | admit | reclaimed | collect | null | unit/andops status=pass（537/537），collect 后即删 Job（TTL 兜底） | null | null | null |
| t2-job-unit-cli | job | andops-unit-cli-db15f797 | ephemeral | machine | admit | reclaimed | collect | null | unit/cli status=pass（117 例：115 passed / 2 skipped），collect 后即删 Job | null | null | null |
| t2-job-systest | job | andops-systest-andops-db15f797 | ephemeral | machine | admit | reclaimed | collect | null | systest/andops status=pass（29/29，suite elapsed 95s），collect 后即删 Job | null | null | null |
| t2-job-static | job | andops-static-shell-syntax-1795170043 | ephemeral | machine | admit | reclaimed | collect | null | static/shell-syntax rc=0，同步收证后即清 Job | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261120-181126/evidence/ | durable | repo | admit | promoted | promote | null | unit ×2 + systest + e2e + checks + runs 4 批共 21 件；指纹 db15f797；回传验收 ① 21/21 ② 逐件 sha256 相等 ③ 移除后 T2 树 0 行 | null | null | null |
| source-1 | source | D:/code/andops/.agents/worktrees/batch-dispatch-and-ledger-close | ephemeral | repo | admit | promoted | promote | null | merge b0b74929（--no-ff）；`worktree_merge_form` verdict=ok | null | null | null |
| feature-branch-1 | feature-branch | feature/batch-dispatch-and-ledger-close | ephemeral | repo | admit | blocked | reclaim | reclaim | 本地分支保留：所属本地工作树因 `temp/` 17 件不可还原内容保留（blocked-human）；远端 ref 已删 | blocked-human | null | null |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/batch-dispatch-and-ledger-close | ephemeral | repo | admit | blocked | reclaim | reclaim | 保留：gitignored `temp/` 17 件（gate/plan/apply 等命令输出）无 blob-reachable / same-path-equal 证据（判据① 未满足）；`.pytest_cache` 5 件 + 4 个 `__pycache__` 目录 72 件按判据① 例外（tracked=0） | blocked-human | null | null |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/batch-dispatch-and-ledger-close | ephemeral | machine | admit | reclaimed | reclaim | null | `git worktree remove` rc=0（无 --force）→ 注册消失 + `DIR_GONE` | null | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-batch-dispatch-and-ledger-close | ephemeral | machine | admit | reclaimed | reclaim | null | 入口 `recycle --env test --branch feature/batch-dispatch-and-ledger-close --json` → `{"state":"reclaimed","rc":0}`（删除并复核消失） | null | null | null |
| job-1 | job | andops-unit-andops-1795160324 | ephemeral | machine | qualify | reclaimed | collect | null | unit/andops：status=pass，同步收证后即删 Job（TTL=7200s 兜底） | null | null | null |
| job-2 | job | andops-unit-cli-1795160386 | ephemeral | machine | qualify | reclaimed | collect | null | unit/cli：status=pass（145963ms，skipped 2 / todo 0），收证后即删 Job | null | null | null |
| job-3 | job | andops-static-shell-syntax-1795160584 | ephemeral | machine | qualify | reclaimed | collect | null | static/shell-syntax：rc=0（unit=andops），证据落 latest/checks/shell-syntax.json，收证后即删 Job | null | null | null |
| active-change-1 | active-change | batch-dispatch-and-ledger-close | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-20-batch-dispatch-and-ledger-close/`（tasks 21/21，`openspec validate --strict` valid） | null | null | null |
| commit-1 | commit | 66a3fd673af1430fb2f2287f827ddcaadd73df99 | ephemeral | repo | admit | promoted | merge | null | 分支尖端 66a3fd67 经 merge b0b74929 入 master | null | null | null |
| master-commit-1 | master-commit | b0b7492953ef31e63ab0e900907308c6865acb1c | durable | repo | admit | created | merge | null | 合并提交（两父：59f78f21 + 66a3fd67），形态复核 verdict=ok | null | null | null |
| archived-change-1 | archived-change | 2026-11-20-batch-dispatch-and-ledger-close | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| session-1 | session | session-b904100d-4653-436b-b1e9-70954bc23a8d | ephemeral | host | admit | archived | archive-session | null | `archive_session` 已归档（宿主返回已归档 + 检出清理 unknown） | null | null | null |
| report-admit | report | dev-notes/governance/20261120-181126/report.md | durable | repo | admit | created | report | null | 本轮集成收口报告（T1 骨架 → T2 填空与追加） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 无 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| `2026.11.20-align-release-version-line` | norm | `and-norm-audit`（准入时刻实跑，diff 面 + 全仓确定性） | fail：确证 4 项 + 待人工确认 4 项（确定性 `check_norms.py .` rc=0/0 error） | 本报告本节 |
| `2026.11.20-batch-dispatch-and-ledger-close` | mixed（norm 面；code 面不适用） | `and-norm-audit`（准入时刻实跑，diff 面 + 全仓确定性） | fail：确证 4 项 + 待人工确认 3 项（确定性 `check_norms.py .` rc=0/0 error） | 本报告本节 |

### 确证 findings（记账 + 台账去向，不阻断合并）

| 分支 | gate | status | source | reason | 去向 |
|------|------|--------|--------|--------|------|
| align | ⑤ 可执行性 | fail | `norms/AGENTS-project.md:215`；`docs/architecture/compatibility.md:101`；实际 tag `1.0.0/1.1.0/1.2.0` | 规范与 compat 载体列要求 `v<主>.<次>.<补>`，落地 tag 无 `v` 前缀且规则未同步改口径 | F-110 |
| align | ④ 内部一致性 | fail | `docs/architecture/compatibility.md:101` vs `:115-117` | 同表自相矛盾：载体列 `v<…>` 与历史映射「现行名」`1.0.0…` 不一致 | F-110（同源，并入） |
| align | ④ 内部一致性 | fail | `docs/user-guide/windows-nginx-frontdoor.md:153-154`；git 历史 `2e8435b9` / `00a0753e` | 页脚 1.2.0 无依据：最后正文变更属 1.1.0（`00a0753e` 仅改页脚，本轮复核成立） | F-111 |
| align | ⑤ 可执行性 | fail | `AGENTS.md:111`；`skills/**/SKILL.md` 28/28 frontmatter `x.y.z` | §六.2 新分派称「skill 文件为 x.y + 结尾必备」，与实际 SKILL.md 形态不符（歧义：可能指 `references/` 标准文件） | F-112 |
| batch | ④ 内部一致性 | fail | `norms/AGENTS-priority.md:14` vs `:98`；`norms/agents-defaults.yaml:383-384` | `pick_n` 同文件两说：§一仍称「取数上限」vs §六「提示位、不截断」 | F-113 |
| batch | ④ 内部一致性 | fail | `norms/AGENTS-docs.md:140` vs `ledger-contract.md:39` / `integration-standards.md:148` | 同句内主体冲突：「台账四 skill」枚举不含 admit，而标准已把关闭归口 admit | F-114 |
| batch | ④ 内部一致性 | fail | `norms/AGENTS-openspec.md:131` vs `ledger-standards.md:58,64,66` | 批次「一树多 change」与 openspec「`create_worktree` name = change 名」互斥，批次路径在规范下不可达 | F-115 |
| batch | ③ 边界与重复 | fail | `norms/AGENTS-skill.md:39` vs `integration-standards.md:148` / `verify-standards.md:174` / `ledger-contract.md:36-39` | 三份随包标准复述 `AGENTS-docs.md:140` 的门禁口径整句，违反「只指针、不复述」 | F-116 |

- 处置依据：`gate-rubric.md` §三 `content_face` 的失败含义 = 「调而不记 / 结论不足」；本轮已实跑并留痕，故内容面判 pass、findings 记账并给去向；先例 `dev-notes/governance/20261113-145709/report.md`「内容面审计 norm / design 均不通过（…非收口阻断，已登记 F-40 / F-41 / F-42）」。
- 待人工确认项（7 条，未阻断）：align 的 `compatibility.md:101` 状态断言无同步触发行、`AGENTS-docs.md:193` 旧「文档版本与代码版本一致」无对象、`§7` 的「代」术语落在次号层、迭代 README 保留已删除的 `**分支**` 页脚；batch 的 `dev-notes/issues.md:7` 取数口径未同步、报告模板无台账关闭槽位、`AGENTS-priority.md` / `AGENTS-docs.md` 页脚未随本轮递增（合并后 `AGENTS-docs` 为 3.8，batch 的 §1.8 改动未计入）。
- 确定性命中提示：`check_norms.py norms` 形式会得 rc=1/22 errors（入参应为规范体系根目录 `.`）；该调用示例与 `integration-standards.md` §8.3 的写法不一致 → 并入 **F-63**（同证据 / 同影响面，追加 2026-11-20 复核证据）。
- 更正（T2 追加，经台核实测）：① `norms/AGENTS-docs.md` 台账页条实际行号为 **141**（上表 `:140` 为偏一行，结论不变）；② `skills/**/SKILL.md` 共 28 份，**其中 25 份**无结尾「最后更新 / 版本」、3 份有，F-112 结论方向不变（frontmatter `x.y.z` 与 §六.2 文本冲突）。
- 台账登记结果：F-110…F-116 共 7 条新建 + 1 条并入 F-63，提交 `6c17c778`（`docs(ledger): register F-110…F-116`），`check_issue_ledger` rc=0。

## 台账去向复核（T2 追加）

- 归档后按承接反查：本迭代在 `dev-notes/issues.md` 与 `dev-notes/backlog.md` 的 `承接:` 行命中数为 **0** → 按契约「无承接行即跳过（幂等）」不执行关闭，不阻断收口。
- `D-11`（台账派发 / 关闭吞吐机制）：本 change 实质交付批次派发与关闭归口（归档 `openspec/changes/archive/2026-11-20-batch-dispatch-and-ledger-close/`），但该行无 `承接:`、去向仍为 `schedule-ledger-dispatch`（拟立）→ 本轮不自动关闭，交 `and-workitem-close` 单件手工关闭（依据 = change 名 + merge `b0b74929` + 归档路径 + 关闭日）。
- `F-96`：由并发台账轮以 `4edef046` 关闭，其承接指向 `exempt-archaeological-iteration-from-triad-gate`，不属本轮对象。

## 异常

| 停止点 | 原因 |
|--------|------|
| 回收（本地工作树 ×2） | `align` 的 `temp/` 1 件、`batch` 的 `temp/` 17 件为 gitignored 不可还原内容（判据① 未满足）→ `blocked-human`，保留并交 `and-feature-discard` 逐对象授权；非停止 |
| 内容面审计 | 两分支 norm 面各报 fail（确证各 4 项），按「记账 + 去向」处理，不阻断合并；见「内容面审计」 |
| 目标机 stale 工作树（batch） | 移除时该工作树 HEAD 为 `abba75ef`（落后本地分支尖端 `66a3fd67`）；工作区 `git status -uall` 为空，`worktree remove` rc=0，非停止 |
| T2 连接中断（systest wait） | 等待期一次 ssh 连接被重置；Job 已于后台 `Complete`（1/1），重连后按同一句柄 `test --collect` 收证 pass，非停止 |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径仅此一处）。
