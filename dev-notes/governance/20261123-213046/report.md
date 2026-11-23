# 集成收口报告 20261123-213046

- 时间：2026-11-23 21:30:46
- 应用：andops
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.1
- 执行入口指纹（entry_fingerprint）：G1 `allowed=true`；会话 `4fe04082-46b6`（Feature Admit Command）对应 git worktree `D:/code/andops` checkout 在 master；盘点 projectID 面 `project_id_source=dsh`（worktree_gate G2 复核通过）

## 要点（先看这里）

- 本轮合并：1 个分支（session-lifecycle-boundary，change `demarcate-host-native-boundary`）；未合并：3 个（原因与重验交接块见「未合并（原因）」区）
- 归档：1 个 change（`2026-11-23-demarcate-host-native-boundary`）；收口提交 / 发布：已提交并推送（T1 结构 + 骨架两笔）
- master 集成验证（T2）：unit / systest 全过（T2 树指纹 3a0a1db）；e2e 整包 fail（entry-contract 断言组 7 红，登记 F-162，不阻断收口）；证据 18/18 回传入库（文件名集合 + 逐件 sha256 相等）
- 需要你处理 / 异常：无停止级异常；实施发现 5 项已登记台账（F-159 / F-160 / F-161 / F-162 / F-163）；D-31 已关闭

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/session-lifecycle-boundary | 2026.11.23-session-lifecycle-boundary | demarcate-host-native-boundary | unit=needed；systest=not_needed；e2e=not_needed（理由均非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（机械 `allowed=true` + AI 语义五项全过） | 已合并(--no-ff, `0b675ddb4ec66d642c4b596f5bf9e25b316c6d22`，形态 ok) | 成功（随 T1 发布） |

- 门禁判据：迭代解析（页脚 `**分支**` 身份锚命中）+ 计划表态（`test-plan.md` ` ```test-stances ` 表态段）+ 三件套齐备与互引 + 迭代↔change 双向一致（携带集 = `demarcate-host-native-boundary`，与页脚 `**change 清单**` 双向一致，无孤儿）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定（`and-feature-assess` 判据口径，`gate-rubric.md` §三）。
- 证据兑现（G3）：unit 两单位 pass——`unit/andops` 669/669、`unit/cli` 115 pass + 2 skipped（0 fail / 0 error），carrier=shared-runner，`code_fingerprint=973af65…` 与当前树一致；`checks/shell-syntax` rc=0 同指纹。`evidence_source`：unit/andops、unit/cli → `2026.11.23-session-lifecycle-boundary`。
- 任务完整性（只报数）：`demarcate-host-native-boundary` 6/6 完成，无未判项。
- 机器取值声明面信号（machine_pinning，advisory）：`demarcate-host-native-boundary` 命中 4 条（0 条 dated）——proposal 下游消费 / design D4 / tasks 1.1 / 1.2，均为机制表述与契约锚引用，无机器寻址事实；`exempted_changes` 空。合规语义判定交 `and-feature-assess` 口径（`norms/AGENTS-deploy.md` §九），本区仅转录。
- 语义面五项（`gate-rubric.md` §三）：`triad_chain` / `evidence_shape` / `task_judgment` / `content_face` / `waiver` 全 pass（明细见下节与节尾说明）。
- 合并前形态：`worktree_merge_form.py` precheck `pending`（退出 0）；合并后 `--before` 复核 `ok`（退出 0，merge_sha 如上）。合并冲突：无。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.23-session-lifecycle-boundary | 全覆盖：R-1 → D1/D2/D3/D5 → unit（契约套件 669 例 + 行集守卫 rc=0）；R-2 → D3/D6 → 静态面（check_docs / check_norms 绿）；R-3 → D4 → 守卫正负样例；R-4 → 分发面（copy-sync 绿） | 对齐 | test-plan 覆盖取舍逐 R 映射，needed 层通过标准可判定且证据已兑现（qualify 报告语义对齐结论一致，准入时刻重判成立） |

- 准入时刻重判留痕：三件套与语义面在本次准入重新求值——合并后 master 树上三件套与证据随合并提交入库（`git log` 0b675ddb 含 42 文件），未出现「准出后删文档」窗口产物；`waiver` 判据：systest / e2e `not_needed` 理由非空且与执行面一致（零工作负载项目，`deploy/project.yaml` 镜像清单为空），只豁免证据义务（T1/G3 消费），T2 集成覆盖按 profile 独立执行、不继承（§3.1）。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| demarcate-host-native-boundary | 过（unit=needed；systest/e2e=not_needed） | 已归档（`openspec archive` rc=0 → `openspec/changes/archive/2026-11-23-demarcate-host-native-boundary/`） | 已合并进主 spec（本项目不设 specs，无 delta 可并；`openspec validate --all` rc=0 无项） | 是（T1 结构提交） |

- 归档资格在合并后重新求值：关联分支已并入 master（merge-base 复核）+ change 6/6 完成（`openspec list` status=complete）→ 满足；归档前按 §六以 feature 尖端 SHA 跑 `worktree_merge_form.py` 历史形态判定（合并后 `--before` 模式同刻已判 `ok`）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: demarcate-host-native-boundary master 收口` | 成功 | T1 结构提交：归档产物随此提交入库（纯 rename，4 文件）；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261123-213046` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交范围仅限本次运行产物（归档产物移动 + 报告骨架），[禁止] 裸 `git add -A`；台账写动作由 ledger CLI 独立提交（committer = ledger CLI，事件 `39f66c6b` / `c0a9ae06` / `e024d05e` / `8a59c334`），按 ledger-standards §9.1 落库义务已先行推送（`ab5ff933..8a59c334`，非 force）——含合并提交 `0b675ddb`；本表两笔 T1 提交在其后，推送事实以推送后 `git status` 与 `rev-list --count` 复核为准。
- 发布判定：`rev-list --count origin/master..master` > 0 → `push origin master`；与提交解耦。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 零清单幂等成功；`up --env test --branch master` 幂等建 ns `andops-master`；环境隔离 `down` 未暴露 → 记「竞争环境」，本轮耗时不可作基线；`warm` 未暴露 → 不适用；e2e 演练自闭环 recycle 后该 ns 已回收 |
| unit | 已执行 | pass——unit/andops 与 unit/cli 双单位 pass（`evidence/unit/{andops,cli}/summary.json`，`code_fingerprint=3a0a1db…` 与 T2 树 a2d9c6b5 一致） |
| integration（系统内） | 已执行 | pass——systest/andops pass（`evidence/systest/andops/summary.json`，同指纹） |
| e2e | 已执行 | fail——整包 1 例 fail，`reason=演练步失败：entry-contract`（断言组 7 红：17-a/b 文案断言、17-c 同名提交 rc=1 空句柄、17-d 文案断言、17-e 同步路径同名未拒复用；pass=230 fail=7）；已登记 F-162，按 §九不阻断收口、不自动回滚 |

- T2 序列：隔离 detached 工作树 `101:~/.andops/worktrees/andops/master-t2-20261123-215634` @ `origin/master`（a2d9c6b5）→ `check --json` 就绪 pass → `down` 未暴露（记竞争环境）→ `test --layer unit`（先于构建）→ `build` / `up` → `test --layer systest` → `test --layer e2e`；全部入口调用经同一显式 `EV_ROOT=<隔离树>/dev-notes/governance/20261123-213046/evidence`、`EV_LATEST=.` 驱动（轮内证据单目录，无分裂）。entry-contract 失败细节：e2e 演练末步宿主侧入口契约校验（`deploy/tests/entry-contract.test.sh`）7 断言红——其余 230 断言与前序全动词演练步（build → up → check → smoke → recycle×2）全过。

### T2 豁免（独立人工确认）

> 计划表态只豁免证据义务（T1 / G3 消费），不是 T2 集成覆盖；T2 跳层必须在逐层记独立确认。本表未落行 = 未豁免、按 profile 全跑。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

### T2 证据门禁

> T2 证据入库前复跑门禁（integration-standards.md §8.4）；任一无红才可提交。本表未落行 = 未复跑、证据不得入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 复跑时刻 2026-11-23T22:10+08:00（master worktree，证据提交前） |
| `check_norms.py` | rc=0 | 按 checker 用法以规范体系根 `.` 为参数复跑 → 0 findings；F-44 文档命令字面 `check_norms.py norms`（传 norms/ 子目录）误红 23 error → 已登记 F-163，本表记录以正确参数形态为准 |

## 生命周期对象清单

> C 表（唯一运行清单；权威 = lifecycle-object-contract.md §四）。本迭代 qualify 侧未落 `lifecycle.json`（已登记 F-161），本轮对象行由 admit 在报告 C 表直接建账；`object_type` / `last_action` / `next_action` 引用契约 A / B 表，`state` 用 §4.2 闭集。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc-session-1 | session | session-17b828cf-49b2-4e30-a5b9-83a52c7f35a1 | ephemeral | host | admit | archived | archive-session | - | 宿主 `archive_session` 返回「已归档」；检出清理状态=unknown（宿主注记「分支始终保留」，只陈述状态、不当作工作树已删证据） | null | null | null |
| rc-local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/session-lifecycle-boundary | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2 白名单（`path=whitelist`）：忽略件仅 `.pytest_cache/`（4 件）+ 3 处 `__pycache__/`（6/1/8 件），均命中工具生成忽略物例外三条件（check-ignore 文件粒度抽样 rc=0、无受跟踪件、逐目录文件数已列）；删除终态四项核查过（注册无该行 + 目录不存在） | null | null | null |
| rc-branch-local-1 | feature-branch | feature/session-lifecycle-boundary | ephemeral | repo | admit | reclaimed | reclaim | - | 先 `--unset-upstream` 摘过期上游再 `branch -d`（未并入即拒的把关保留），输出 `Deleted branch … (was 2b80fe98)`；全程无 `-D` | null | null | null |
| rc-remote-ref-1 | remote-ref | origin/feature/session-lifecycle-boundary | ephemeral | repo | admit | reclaimed | reclaim | - | `git push origin --delete` rc=0，远端回执 `[deleted]`；还原线索 SHA `2b80fe9846cad4b730510aae34b7d23ead0bda6b`（远端删除不可回滚） | null | null | null |
| rc-target-worktree-1 | target-worktree | 101:/root/.andops/worktrees/andops/feature/session-lifecycle-boundary | ephemeral | machine | admit | reclaimed | reclaim | - | ssh 直驱 `git worktree remove`（无 --force）rc=0；终态核查：worktree list 无该行 + 目录消失 | null | null | null |
| rc-ns-1 | k8s-ns | andops-feature-session-lifecycle-boundary | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 `recycle --env test --branch feature/session-lifecycle-boundary` 四态：已回收=1（删除并复核消失）/ 已不存在=0 / 不应删=0 / 删除失败=0；一次性域随 ns 连带 | null | null | null |
| rc-image-tag-1 | image-tag | （零清单，无候选） | ephemeral | machine | admit | not_applicable | reclaim | - | 零工作负载项目（deploy/project.yaml 镜像清单为空）；recycle 镜像候选空集 → 免采引用快照（reclaim-contract §二判据精化） | null | 候选空集（零镜像清单） | policy |
| rc-change-1 | active-change | demarcate-host-native-boundary | ephemeral | repo | admit | archived | archive | - | `openspec archive` rc=0；`openspec validate --all` rc=0（第二道防线） | null | null | null |
| rc-evidence-1 | test-evidence | dev-notes/feature/2026.11.23-session-lifecycle-boundary/test-reports/ | durable | repo | admit | promoted | promote | - | 随合并 `0b675ddb` 入 master（42 文件含迭代四件 + latest/ + runs/ 闭集件） | null | null | null |
| rc-master-commit-1 | master-commit | 0b675ddb4ec66d642c4b596f5bf9e25b316c6d22 | durable | repo | admit | promoted | merge | - | `worktree_merge_form.py --before` verdict=ok（第一父 ab5ff933 / 第二父 2b80fe98） | null | null | null |

| rc-t2-worktree-1 | target-worktree | 101:/root/.andops/worktrees/andops/master-t2-20261123-215634 | ephemeral | machine | admit | pending-reclaim | reclaim | reclaim | detached @ `origin/master` a2d9c6b5；证据已回传（18/18 对拍相等）；移除待证据入库后按 §三 执行（终态核查见追加行） | null | null | null |
| rc-t2-evidence-1 | test-evidence | dev-notes/governance/20261123-213046/evidence/ | durable | repo | admit | promoted | promote | - | 回传验收三判据：① 文件名集合相等（18=18）② 逐件 sha256 相等 ③ 隔离树 porcelain 除 EV_ROOT 证据件外无其他残留；随 T2 证据提交入库 | null | null | null |

节尾说明：`git clean -fd` 对忽略件不生效（git 语义：忽略件需显式 `-x`，被 `[禁止]`），本轮白名单忽略件最终随 `git worktree remove` 目录级移除——例外三条件已证其为工具生成物（pytest / python 字节码缓存），无人工内容，无丢失。目标机 base clone 内遗留的单分支 fetch 引用（`refs/remotes/origin/feature/session-lifecycle-boundary`）不在本 skill 分属表（§五），不入本轮回收，留待盘点对账（`and-env-inspect` / `and-feature-discard` 授权通道）。

T2 追加（2026-11-23 22:20+08:00，回收处置收敛）：`rc-t2-worktree-1` → `reclaimed`——证据件 18/18 `blob-reachable` 取证（取证口径：本地提交 `be9770ee` 推送后，目标机 base clone `fetch origin master`，对 `git ls-tree -r be9770ee -- dev-notes/governance/20261123-213046/evidence` 的 18 个 blob 逐件 `git cat-file -e` 全部可达）→ 通道 2 白名单清理（`git clean -fd -- dev-notes/governance/20261123-213046`，清理后 porcelain 空）→ `git worktree remove` rc=0（无 --force）；终态核查：base clone `worktree list` 无该行 + 目录消失。ns 终态（只读观测）：`andops-master` 已被 e2e 演练自闭环回收，集群仅余 3 个未合并 feature 分支的 ns（非本轮对象）。

## 实施发现登记

> 来源：feature 侧准出报告「实施发现 + 待登记清单」2 项 + 本轮 admit 收口发现 1 项；按 integration-standards.md §十 经 `and-workitem-register` 通道登记（ledger 事件流，committer = ledger CLI）。

| 编号 | 类型 | 一句话 | 去向 / 状态 |
|------|------|--------|------------|
| F-159 | F | `check_lifecycle_object_list` 存量红 17 处（`2026.11.22-docs-restructure/lifecycle.json` 实例 lifetime 失配 + `next_action="-"`），master 同态 | 已登记（`62 [3,4,3,2,3]` / P1 / 待修；去向 fix-legacy-lifecycle-instances 拟立；事件提交 `c0a9ae06`） |
| F-160 | F | 宿主能力槽位缺口未入能力登记表（worktrees 建删 / schedule / subagent 编排 / 子会话归档，host-boundary.md §五） | 已登记（`38 [2,2,1,2,3]` / P2 / 待修；去向 declare-host-capability-slots 拟立，与 F-151 / D-19 立项时一并裁决可合并；事件提交 `e024d05e`） |
| F-161 | F | 迭代 `2026.11.23-session-lifecycle-boundary` 无 C 表运行清单（qualify 未创建 lifecycle.json），admit 无实例可更新 | 已登记（`54 [3,4,1,2,3]` / P1 / 待修；去向 create-lifecycle-json-at-qualify 拟立；事件提交 `8a59c334`） |
| F-162 | F | master 集成验证（T2）e2e 整包 fail——entry-contract 断言组 7 红（17-a/b/d 文案断言、17-c 同名提交 rc=1 空句柄、17-e 同步路径同名未拒复用；pass=230 fail=7） | 已登记（`61 [4,3,3,2,2]` / P1 / 待修；去向 fix-entry-contract-dup-assertions 拟立；事件提交 `2511c588`） |
| F-163 | F | 集成收口标准 §8.4（F-44）命令字面 `check_norms.py norms` 参数口径与检查器用法不符（传 norms/ 子目录误红 23 error；正确形态 `check_norms.py .` rc=0） | 已登记（`49 [2,5,1,2,1]` / P2 / 待修；去向 fix-f44-norms-root-arg 拟立；事件提交 `562ace2b`） |

- 台账关闭：D-31 已关闭（依据 = change `demarcate-host-native-boundary` + merge SHA `0b675ddb` + 归档路径 + 关闭日 2026-11-23；事件提交 `39f66c6b`），`check_issue_ledger` / `check_demand_backlog` 复核 rc=0、`ledger.py precommit` 投影对拍 ok。F-95 / F-151 / D-19 承接行结转不关闭（其 change 未在本迭代落地）。五候选 `ledger.py accept` 预检均「受理」，Q2 理念冲突人判逐条留痕（无冲突）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/skill-contract-alignment | 2026.11.23-skill-contract-alignment | dedupe-input-contract-judgments | 全层 not_needed（表态段齐备） | 静态检查证据过期：`checks/shell-syntax` 证据代码指纹与当前树不一致（视同未执行，重跑即愈）——唯一阻断项 |
| feature/converge-fingerprint-exclude-face | 2026.11.23-converge-fingerprint-exclude-face | converge-fingerprint-exclude-face | 缺失（无机器读表态段） | 测试计划缺失（未表态 = 未豁免）→ unit/systest/e2e 全层 needed 而证据缺失（已扫描 0 个证据根目录）；`checks/shell-syntax` 无证据（视同未执行） |
| feature/ledger-reliability-norm-surface | 2026.11.23-ledger-reliability-norm-surface | align-norm-surface-with-ledger-projection 等 4 change | 缺失（无机器读表态段） | 测试计划缺失（未表态 = 未豁免）→ unit/systest/e2e 全层 needed 而证据缺失（已扫描 0 个证据根目录）；`checks/shell-syntax` 无证据（视同未执行） |

- 三对象 `docs_triad` 机械值齐备（R/D/T 结构 ok），任务完整性均完成（8/8、7/7、3/3），携带集与声明一致；阻断面集中在 G3 证据义务与表态段缺失，属质量类原因，git 状态类（已推送、工作区净）未列为原因。
- 附加事实（notes 透传）：converge 与 ledger 两迭代 README 缺页脚 `**分支**`（全 ref）身份锚——引擎按命名声明判定并记 mismatch note；回 qualify 重验时 [推荐] 一并补页脚（`norms/AGENTS-docs.md` §1.8 迭代身份锚）。

### 重验交接块（reverify 原样透传，回 and-feature-qualify 的交接基座）

**feature/skill-contract-alignment**：

```json
{
  "expected_fingerprint": "f969c8fb0393ad663c95cc6397f118eaef72a0cf1e1afa2e06923a8fb3def65c",
  "needed_layers": {},
  "machine_pointer": "101",
  "master_ahead_commits": 0
}
```

**feature/converge-fingerprint-exclude-face**：

```json
{
  "expected_fingerprint": "36e6f6f1d059578d4ea3b047d85dcd0aa7c1e2b7ae87274ffd8b494950bd5e50",
  "needed_layers": {
    "unit": ["andops", "cli"],
    "systest": ["andops"],
    "e2e": null
  },
  "machine_pointer": "101",
  "master_ahead_commits": 0
}
```

**feature/ledger-reliability-norm-surface**：

```json
{
  "expected_fingerprint": "deb11185ef7a977fb99dbe7c004a540bdf7699269dc1177a60cc32b4dd684b56",
  "needed_layers": {
    "unit": ["andops", "cli"],
    "systest": ["andops"],
    "e2e": null
  },
  "machine_pointer": "101",
  "master_ahead_commits": 0
}
```

- 块语义 = 判定时刻快照；本轮 T1 收口提交推送后 master 已领先，重验轮合入 master 后以新树重跑 G3 重取（`worktree_merge_check.py` docstring 输出段为字段语义唯一权威）。

## 内容面审计

- 本轮合并对象的迭代页脚 `**内容面**` = `code` → 无独立审计面，本节不适用（closeout-orchestration.md §三：`code` 面按 `norms/AGENTS-code.md` 既有纪律，本轮机器判定按「不适用（无 audit 面）」记）。

## 异常

| 停止点 | 原因 |
|--------|------|

- 本轮无停止点（目标塌情形未出现）；记账 + 继续项均已入各节。

## 图例

- 短把手：M = D:/code/andops（master worktree）。

**最后更新**：2026-11-23
**版本**：0.3（T1 骨架 0.1 + T2 填空 0.2 + T2 树处置收敛追加 0.3；后续只按追加纪律记「更正」行）
