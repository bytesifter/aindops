# 集成收口报告 20261126-225454

- 时间：2026-11-26 22:55:00
- 应用：andops（projectID `3381949a6a784e6d7ad92b28025c45963eec03d0`）
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.2
- 执行入口指纹（entry_fingerprint）：G1 手工核验通过；branch = `master`；worktree = `D:/code/andops`；host = 本机；session = `session-5883d3ed-d88b-4be4-a944-12543082891d`（本次调用会话；轮末归档）
- 本轮性质：**单分支准入 + 单分支门禁拦截**——`feature/evidence-reclaim-chain` 承载 8 条 change 合并归档；`feature/closeout-gate-consistency` 门禁未过不合并（绑定回退假阳性，实施发现 F-175）
- 快照说明：门禁判定于合并前 feature worktree（HEAD `d141fc13`）；合并前 master `before = 12921902`（含并发会话台账事件 F-172，与本轮写入面不相交）；合并 `--no-ff` 产生 `0186900d`；本报告骨架落于其后

## 要点（先看这里）

- 本轮合并：1 个分支（evidence-reclaim-chain，8 条 change）；未合并：1 个（closeout-gate-consistency——自身交付全绿，唯一阻断是引擎绑定回退假阳性，见「未合并（原因）」）
- 归档：8 个 change（`2026-11-26-*` 名册）；台账关闭归口 8 条（F-61 / 71 / 74 / 75 / 80 / 84 / 86 / 100，checker 复绿）；实施发现登记 8 条（F-173..F-180）
- 收口提交 / 发布：T1 结构 + 骨架 + 台账 17 笔，随本轮发布推送
- 需要你处理 / 异常：F-100 存量 23 项删除授权未获（任务 5.2 待人工确认执行）；F-61 stale 真机样本不可构造（能力缺口 F-180）；closeout-gate-consistency 需先修 F-175 再重验

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/evidence-reclaim-chain | 2026.11.25-evidence-reclaim-chain | trace-garbled-evidence-path, anchor-discard-result, recycle-pod-health-aware, extend-once-domain-reclaim, audit-workspace-strays, clarify-ignored-exemption-coverage, retry-empty-worktree-dir, exclude-deploy-baseline-from-residue（8 条） | unit / systest / e2e 均 needed（```test-stances``` 三层全 needed 带非空理由） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（机械 `allowed=true`；语义 `allow`；bootstrap 留痕） | 已合并(--no-ff, `0186900d`，形态 ok) | 成功（随 T1 发布） |

- 门禁读面：`worktree_merge_check.py --dir <feature worktree> --branch feature/evidence-reclaim-chain --iteration 2026.11.25-evidence-reclaim-chain --profile delivery`（`--dir` 显式指向待判 feature worktree）。**口径插曲**：以 DSH 镜像副本（`.dsh/skills/_shared/`）首跑得 `allowed=false`（4 条「口径不可比」+ shell-syntax stale），实证为分发副本模块根解析错误（`parents[2]` → `.dsh/`，scheme 现算回落内置兜底 `0adb34168f2f`）的伪阻断——换**仓根源副本**（`skills/_shared/`，单一引用基准）同参复跑 `allowed=true` 全层 pass；已登记 F-173（副本取根）与 F-174（`fingerprint.excludes` 内 `tasks.md` 重复条目，两口径内容差异源）。
- 判据顺序：三件套齐备（全 ok）→ 迭代↔change 双向一致（携带集 8 条与页脚 `**change 清单**` 双向一致、无孤儿）→ 任务完整性（只报数，见下）→ G3 证据兑现（三层全 pass + shell-syntax pass）。`evidence_source` 四个证据单元全部命中本迭代 `test-reports/latest/`，无回落面。
- 计划表态与证据（以 `summary.json` 为准）：unit/andops **736 pass**、unit/cli **117 pass + 2 skip**、systest/andops **29 pass**（契约套件整体 323 pass）、e2e **1 pass**（全动词演练含 recycle×2 幂等）、static `shell-syntax` **rc=0**；全族同代码指纹 `349e926…`、口径 `aeba16f6acd1`，carrier=shared-runner。
- 任务完整性（只报数，交人判）：6/8 全勾；`extend-once-domain-reclaim` 8/9（5.2 存量删除授权未获——**窗口内闭环**：qualify 已判删除动作待人工确认、判据与 dry-run 已验）；`recycle-pod-health-aware` 7/11（4.1/4.2/5.1 真机 stale 样本不可构造——**跨域交接**：记 `not_executed` + 代偿证据（离线 21-d 放行用例 + 真机健康 Job 拒收）；能力缺口登记 F-180）。判定：均不阻断归档（archive 阶段放行窗口 / 跨域两态）。
- **bootstrap 通道三项留痕**（本轮改动命中 `evidence-contract.md` / `verify-standards.md`，gate-changing）：
  - ① 按分支口径判一次：`allowed=true`，分支 fp `349e926…`（scheme `aeba16f6acd1`）；
  - ② 双指纹留痕：分支口径 fp `349e926…` / master 合并后 fp `7b8daaf…`（同 scheme；差异经 `git diff d141fc13..0186900d` 对拍 = 仅 `dev-notes` 台账四件 + 事件流一行——并发会话 F-172 事件行，非代码面）；
  - ③ 合并后 master 侧复核：合并提交 `0186900d` 树上以同一文件口径现算 fp `7b8daaf…`；部署与全层验证由 T2 在推送后的 master 上执行。
- 机器取值声明面信号（`machine_pinning`，advisory，非阻断）：items=5 条（extend-once-domain-reclaim proposal :5/:35、recycle-pod-health-aware proposal :36 + design :8、trace-garbled-evidence-path tasks :27），`dated` 分布全 false；exempted_changes=[]；qualify 侧 assess 同判 `warning`——均为当轮环境事实陈述（`101` 为解析 `machines/active` 的当轮目标机），判据 `norms/flow/AGENTS-deploy.md` §九。
- AI 门禁层语义检查：证据均由入口收证派生（`summary.json` 含 timing / carrier / counts，时间线 submit→terminal→collect 单调），无手写嫌疑；e2e 计数 1 例 pass 与计划「整包 1 份」一致；无形状矛盾。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.25-evidence-reclaim-chain | 全覆盖：R-1..R-8 ↔ design 下游承接表逐行映射 8 change ↔ test-plan 三层通过标准（含真机附加判据 F-100 dry-run 递减 / F-61 逐 pod 依据） | 对齐 | `requirements.md` §需求清单 8 项与 §下游承接项 8 行一一对应；test-plan 覆盖取舍段与改动面（入口三动词 + 四契约 + 校验器 + 提交纪律）一致；三层全 needed 与「风险在删除路径与证据落点」的理由相称 |

- 语义面判据来源：`_shared/references/gate-rubric.md` §三–§五；机械面直接取引擎输出，未另造一套。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| trace-garbled-evidence-path | 过（三层 needed） | 已归档（`2026-11-26-trace-garbled-evidence-path`） | 项目不设 specs（`.gitkeep`） | 是（T1 结构提交） |
| anchor-discard-result | 过 | 已归档（`2026-11-26-anchor-discard-result`） | 同上 | 是 |
| recycle-pod-health-aware | 过（跨域交接放行） | 已归档（`2026-11-26-recycle-pod-health-aware`） | 同上 | 是 |
| extend-once-domain-reclaim | 过（窗口内闭环放行） | 已归档（`2026-11-26-extend-once-domain-reclaim`） | 同上 | 是 |
| audit-workspace-strays | 过 | 已归档（`2026-11-26-audit-workspace-strays`） | 同上 | 是 |
| clarify-ignored-exemption-coverage | 过 | 已归档（`2026-11-26-clarify-ignored-exemption-coverage`） | 同上 | 是 |
| retry-empty-worktree-dir | 过 | 已归档（`2026-11-26-retry-empty-worktree-dir`） | 同上 | 是 |
| exclude-deploy-baseline-from-residue | 过 | 已归档（`2026-11-26-exclude-deploy-baseline-from-residue`） | 同上 | 是 |

- 归档资格在合并**之后**重新求值：分支已并入 master（`0186900d`）；任务完整性两态经人判口径放行（窗口 / 跨域，见门禁节报数）；`openspec archive --yes` 8/8 rc=0；`openspec validate --all` rc=0（归档后无 items）作第二道防线。
- 台账关闭归口：按承接反查命中 8 条（F-61 / 71 / 74 / 75 / 80 / 84 / 86 / 100，`承接:` 段 = 本迭代），逐条经 `ledger.py append close` 移入索引段（依据 = change 归档路径 + merge `0186900d` + 关闭日 2026-11-26），幂等；`check_issue_ledger` / `check_demand_backlog` 复核 rc=0。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: evidence-reclaim-chain master 收口` | 成功（随 T1 发布） | T1 结构提交：归档产物（8 目录迁入 + changes/ 移除）+ `lifecycle.json` admit 更新；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261126-225454` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + lifecycle 更新 + 报告骨架）；台账 17 笔提交由 ledger CLI 独立落库（发现其不推送，登记 F-176），随本轮发布一并推送；HEAD 领先 `origin/master` → 发布。
- 工作区存留非本轮产物（不纳入提交）：`.dsh/.andops-manifest.json` 改动 + `.dsh/tmp-dispatch/`、`tmp-plan2.json`、`tmp_dispatch_n.py`、`tmp_items.py`、`tmp_plan2.py` 未跟踪件——上一 dispatch 会话滞留物，交 `and-env-tidy` 清理审计（同域见 F-171）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass；`build` 零清单幂等（零镜像产出）；`up --env test --branch master` 确保 ns `andops-master`；隔离树 detached @ `b8d11460`（origin/master），未复用共享 master worktree |
| unit | 已执行 | andops **736 pass**（736/736）；cli **117 pass + 2 skip**；同 fp `b4cf4810`，carrier=shared-runner |
| integration（系统内） | 已执行 | andops **29 pass**；同 fp `b4cf4810` |
| e2e | 已执行 | 整包 **1 pass**（build → up → check → smoke → recycle ×2 → 入口契约；e2e [禁止] --async，同步执行）；同 fp `b4cf4810` |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，`delivery` 全层（env=auto）；失败不阻断收口。

- **T2 追加（首轮作废与重跑）**：首轮 T2（fp `5eb7bb38`，树 @ `0beb9f76`）unit/andops 1 例失败——`test_repo_ledger_passes` 实为**台账红传播**：本轮登记 F-176 证据列含检索式字面竖线，投影行被吞列致 `check_issue_ledger` 红（F-156 同款陷阱复发，守卫按设计拦截）。修复（update 事件，master 推进 `b8d11460`）后 T2 树重定向并**全层重跑**，本表四行为重跑终值；首轮 unit / systest 证据已弃（未入库），首轮 systest Job 经 collect 清理、unit Jobs 经 collect 清理。
- **T2 追加（口径）**：环境隔离 = 入口未暴露 `down`（`--help` 无该动词）→ 记「竞争环境」，本轮耗时不可作基线；`warm` 未暴露 → 不适用。`test` 提交与收证均按缺省派生 ns `andops-detached-<fp 前 7>` 同口径配对（`--branch master` 仅用于 `up` 部署面）；首轮曾以 `--branch master` 收证被拒（ns 派生不一致，参数口径非执行树漂移，未发生恢复重跑）。
- **T2 追加（收证回传验收三项）**：闭集 21=21（目标机 evidence 全树 vs 本机档案袋）；逐件 md5 相等 21/21；目标隔离树 `git status --porcelain -uall` 除本轮证据面（`?? dev-notes/governance/20261126-225454/evidence/`）外 **0 改动**。一次性域 `b4cf4810` 与首轮 `5eb7bb38` 域均用后即清；派生残留 ns `andops-detached-0beb9f76` 经入口 `recycle --ns` 回收（已回收=1，复核消失）。
- **T2 追加（回收终态）**：feat2 派生对象全收敛——目标机工作树 remove rc=0（通道 1，目录消失）；bare 分支 ref 基线对齐（`48e662fd`→`b8d11460`，ff-only）后 `branch -d` rc=0（was `d141fc13`）；入口 recycle ns 幂等命中（已不存在=1）；本地工作树 remove rc=0（注册移除、目录不存在、worktrees_api 无记录）；本地分支 `--unset-upstream` 后 `-d` rc=0；远端分支已删（还原线索 `d141fc13`）。终态详见 C 表追加行（`target-branch-1` / `residual-ns-1` / `t2-wt-1` / `ev-t2` 与三行 pending-reclaim 推进为 reclaimed，同源落 `lifecycle.json`）。feat1（closeout-gate-consistency，未合并）本地与目标机对象均保留不动。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （空——按 `delivery` 全层执行，不继承计划表态） | | | |

### T2 证据门禁

> T2 证据入库前复跑门禁；任一无红才可提交。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 首跑红（F-176 证据列字面竖线吞列，列数 10 ≠ 9）→ update 修复后复绿（2026-11-26 23:12）；终录 23:27 rc=0 |
| `check_norms.py`（`.`） | rc=0 | 仓库根口径；2026-11-26 23:10 与 23:27 两跑均 rc=0 |
| `check_core_snapshot.py` | rc=0 | OK（权威对拍；快照 19 件，23:27） |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `_shared/references/lifecycle-object-contract.md` §四）；同源落 `dev-notes/feature/2026.11.25-evidence-reclaim-chain/lifecycle.json`（qualify 10 行 + admit 更新 12 行）

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| src-1 | source | norms/ + skills/ + deploy/ + dev-notes/ + openspec/ | ephemeral | repo | admit | promoted | merge | -> | 随 merge `0186900d` 并入 master（双亲 `12921902` + `d141fc13`） | null | null | null |
| commit-1 | commit | 955c37fb | ephemeral | repo | admit | promoted | merge | -> | 证据提交随 merge `0186900d` 入 master | null | null | null |
| branch-1 | feature-branch | feature/evidence-reclaim-chain | ephemeral | repo | admit | pending-reclaim | merge | reclaim | 远端已删（[deleted]，还原线索 `d141fc13`）；本地分支待删 | null | null | null |
| tw-1 | target-worktree | 101:~/.andops/worktrees/andops/evidence-reclaim-chain | ephemeral | machine | admit | pending-reclaim | gate | reclaim | 门禁过；基线对齐后 remove | null | null | null |
| ns-1 | k8s-ns | andops-feature-evidence-reclaim-chain | ephemeral | machine | admit | pending-reclaim | gate | reclaim | 门禁过；入口 recycle 待执行 | null | null | null |
| ev-unit-andops | test-evidence | …/test-reports/latest/unit/andops/ | durable | repo | admit | promoted | promote | -> | summary.json pass（736）；fp `349e926…` 随合并入库 | null | null | null |
| ev-unit-cli | test-evidence | …/test-reports/latest/unit/cli/ | durable | repo | admit | promoted | promote | -> | summary.json pass（117+2 skip） | null | null | null |
| ev-systest-andops | test-evidence | …/test-reports/latest/systest/andops/ | durable | repo | admit | promoted | promote | -> | summary.json pass（29） | null | null | null |
| ev-e2e | test-evidence | …/test-reports/latest/e2e/ | durable | repo | admit | promoted | promote | -> | 全动词演练 1 pass | null | null | null |
| ev-check-shell-syntax | test-evidence | …/test-reports/latest/checks/shell-syntax.json | durable | repo | admit | promoted | promote | -> | rc=0 | null | null | null |
| merge-1 | commit | 0186900d | ephemeral | repo | admit | promoted | merge | -> | 形态 ok（postmerge）；bootstrap master 口径 fp `7b8daaf` 与分支差集 = 台账 F-172 事件行 | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/evidence-reclaim-chain | ephemeral | repo | admit | reclaimed | reclaim | -> | push --delete 回执 [deleted]；还原线索 `d141fc13…` | null | null | null |
| session-1 | session | 无（盘点关联面为空） | ephemeral | host | admit | not_applicable | validate-identity | -> | worktree_inventory 关联面空——归属会话不存在，删除前置按「不存在」成立 | null | 无宿主会话映射 | inventory |
| image-tag-1 | image-tag | （零工作负载，候选空集） | ephemeral | machine | admit | not_applicable | reclaim | -> | 候选空集免采快照 | null | 候选空集 | policy |
| chg-trace-garbled-evidence-path | active-change | trace-garbled-evidence-path | ephemeral | repo | admit | archived | archive | -> | archive rc=0 → `archive/2026-11-26-…`；validate rc=0 | null | null | null |
| chg-anchor-discard-result | active-change | anchor-discard-result | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-recycle-pod-health-aware | active-change | recycle-pod-health-aware | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-extend-once-domain-reclaim | active-change | extend-once-domain-reclaim | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-audit-workspace-strays | active-change | audit-workspace-strays | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-clarify-ignored-exemption-coverage | active-change | clarify-ignored-exemption-coverage | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-retry-empty-worktree-dir | active-change | retry-empty-worktree-dir | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |
| chg-exclude-deploy-baseline-from-residue | active-change | exclude-deploy-baseline-from-residue | ephemeral | repo | admit | archived | archive | -> | 同上 | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/closeout-gate-consistency | 2026.11.25-closeout-gate-consistency | fix-norms-root-arg, wire-triad-producer, define-session-handoff, check-stance-declaration, unify-change-list-separator, scope-iteration-gates（6 条） | unit / systest / e2e needed（显式 `--iteration` 后计划可解析；页脚身份锚缺失） | 迭代解析失败（页脚 `**分支**` 缺失）→ 绑定「声明了没做」×10 fail-closed；10 条全部为**其他分支已合并归档**的历史迭代 change（docs-restructure / norm-tier-and-authority / align-norm-four-layers），判**绑定回退假阳性**（登记 F-175）——分支自身携带集与声明双向一致、三层证据全绿（fp `c5cece5`，口径 `aeba16f6acd1`），回 qualify 先补页脚身份锚（或候 F-175 修复）再重验 |

- 引擎 `reverify` 重验指引块（原样透传，交接基座；指纹 / 义务面 / 机器指针 / 主干落后数直接取块内值）：

```json
{
  "expected_fingerprint": "c5cece5c41004de86a4d5754d6e70dfe894fb77e0838d47b8f66e690591f7eeb",
  "needed_layers": {
    "unit": ["andops", "cli"],
    "systest": ["andops"],
    "e2e": null
  },
  "machine_pointer": "101",
  "master_ahead_commits": 2
}
```

- 判定读面备注：该对象首跑（镜像副本 + 缺省迭代解析）曾叠加「测试计划缺失 + 证据缺失 ×3 + shell-syntax 无证据」五条原因，均为迭代解析失败的连锁读面 + F-173 口径伪影；显式 `--iteration` + 仓根源副本复跑后唯一剩余原因为绑定假阳性（上述）。重验时 [必须] 用仓根源副本引擎。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.25-evidence-reclaim-chain | mixed（norm + code） | and-norm-audit（norm 面，准入时刻复判准出侧结论） | 黄：7 维 pass / 1 维待确认，findings 0；2 条待人工确认（AGENTS-deploy §3.2 缺 deadline 形态、链接基址）均正文边界形态、已带去向（F-178 / 既有仓级） | dev-notes/feature/2026.11.25-evidence-reclaim-chain/test-reports/norm-audit.md |
| 2026.11.25-evidence-reclaim-chain | code 命中面 | 不适用（无 audit 面） | 按 `gate-rubric.md` §三 code 面口径：本轮机器判定按「不适用（无 audit 面）」记 | — |

## 实施发现去向

> 收口中发现的本批之外的既有缺口，逐条带去向（已交 `and-workitem-register` 登记，评分经 `ledger.py score` 复算）。

| 编号 | 发现 | 评分 / 优先级 | 去向 |
|------|------|--------------|------|
| F-173 | 准入引擎分发副本（`.dsh/skills/_shared/`）模块根解析到 `.dsh/`，scheme 现算回落内置兜底 → master 侧门禁伪「口径不可比」 | 59 [4,3,1,4,2] / P1 | `align-fingerprint-scheme-replica-root`（拟立） |
| F-174 | `norms/agents-defaults.yaml` `fingerprint.excludes` 含重复条目 `tasks.md`，带重复清单与去重语义哈希分叉（F-173 的内容面差异源；去重须与 scheme 迁移同步声明） | 49 [3,3,1,2,3] / P2 | `dedupe-fingerprint-excludes`（拟立） |
| F-175 | 绑定「按声明判定」回退的扫描面为树级迭代全集，页脚缺失即对已归档 change 误报「声明了没做」（本轮 closeout-gate-consistency 阻断根因） | 52 [3,3,1,3,3] / P1 | `scope-binding-scan-to-branch-footprint`（拟立，与 F-02 / F-153 同族定案） |
| F-176 | `ledger.py append` 只提交不推送，「append 即自动提交推送」文实不符（本轮 14 笔滞留本地，随收口发布补推） | 48 [3,3,1,3,1] / P2 | `wire-ledger-push-after-append`（拟立） |
| F-177 | `check_report_schema.py` governance 模板模式 11 条既有 schema↔模板表头漂移（随本轮合并入库） | 50 [3,3,1,3,2] / P1 | `align-governance-report-schema-headers`（拟立） |
| F-178 | 规范正文相对链接基址不统一（约 200 条仅副本落点可解析；advisory 11 条与基线同数） | 46 [2,4,1,2,2] / P2 | `unify-norm-link-base`（拟立，与 F-169 同批） |
| F-179 | `check_stray_files.py` / `worktree_shell_clean.py` 已入库但未接入收口 / 治理套件，判据无自动执行面 | 48 [3,3,1,3,1] / P2 | `wire-stray-shellclean-into-closeout`（拟立） |
| F-180 | F-61 stale 真机样本在 101 不可构造（kubelet 按 deadline 终止），真机验收路径缺失（本轮记 cross-domain not_executed + 代偿证据） | 40 [2,2,1,2,4] / P2 | `stale-sample-machine-capability`（拟立，交 machine-provision 评估） |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止——本轮无目标塌事件） | |
| 记账项 | 引擎镜像副本口径伪影（F-173 / F-174）：首轮门禁 5 条伪原因，换仓根源副本复跑即愈；重验口径已写进「未合并（原因）」备注 |
| 记账项 | ledger append 不推送（F-176）：17 笔 docs(ledger) 提交随本轮发布统一推送 |
| 记账项 | register 事件组装污染与修复：F-173/174/175 首笔经 PowerShell 双引号组装混入控制字符（投影断列 4 列），已用 update 事件正路重写（提交 `200c5fd7` / `b4afcf48` / `6bc1e730`），checker 复绿；后续事件改经 Python 组装 |
| 记账项 | 并发会话台账写入（F-172，22:38 提交）：非本轮 actor，写入面不相交；合并 before SHA 相应取 `12921902` |
| 记账项 | master 工作区滞留上一 dispatch 会话临时件 5 项（未跟踪）+ `.andops-manifest.json` 改动：非本轮产物不纳入提交，交 `and-env-tidy` 清理审计 |
| 记账项 | 轮末会话归档宿主拒绝（blocked-host）：`archive_session session-5883d3ed…` 被拒（workspace/session-active——本报告所在回合仍在运行）；回退宿主 UI 交人，本会话转入闲置后可归档或并入下一轮收口 |

## 图例

- 短把手：M = D:/code/andops（完整路径只在图例出现一次）。

---

**最后更新**：2026-11-26
**版本**：0.3（T2 追加 + 轮末会话归档宿主拒绝记因；T1 判定未改写）
