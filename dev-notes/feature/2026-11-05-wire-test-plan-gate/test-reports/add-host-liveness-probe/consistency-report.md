# change↔代码一致性核对报告：add-host-liveness-probe

- **核对时间**：2026-11-04
- **档位（profile）**：`delivery`（判定规则：仅带 `<file>:<lines>` 证据的 CRITICAL 停下，其余 finding 记账继续）
- **核对方式**：openspec 自带核对能力（openspec-verify-change 流程），只读；实现证据由宿主逐需求检索取得
- **change 列表来源**：`worktree_branch_changes.py` 于本步骤**重取**（非复用前置门禁快照）：`verdict=complete`，changes=`[add-host-liveness-probe (source=branch, 29/29)]`

## 结论

**可复核 CRITICAL 数：0**

- Completeness：29/29 任务完成（`openspec instructions apply` progress: total=29, complete=29, remaining=0, state=all_done）
- Spec Coverage：8/8 条 ADDED requirement 全部命中实现证据
- Correctness：8/8 需求实现映射成立；21 个场景全部有测试断言或实现证据覆盖
- Coherence：设计决策 D1–D8 全部遵循；代码与项目既有模式一致

## 前置门禁留痕（verify-standards §二）

| 门禁项 | 结果 | 依据 |
|--------|------|------|
| 执行入口 | 通过（非 master 游离态，已落 `feature/add-host-liveness-probe`） | `worktree_ops_gate.py` allowed=true；clever-comet HEAD=efe878c |
| change 完整性（第一半） | `complete`（29/29） | `worktree_branch_changes.py`（修复 Windows 多 openspec 入口解析后实跑） |
| change 完整性（第二半） | `complete`（29/29） | `worktree_merge_check.py --completeness-only`：total=29, done=29, incomplete=0 |
| 本地镜像同步 | 已执行（改动命中 `skills/`） | `local_copy_sync.py`：mirrored=14, removed=0；镜像改动已随分支提交（cb892f9） |
| undecidable 解除留痕 | 无需人判放行 | 裸名直调命中损坏 bun launcher（指向已卸载的 `C:\Users\nixgn\node_modules\...`，rc=1）；`shutil.which` 绝对路径（npm 官方 shim，`D:\Program Files\nodejs\openspec.CMD` → 全局 js 实存）调用成功 29/29；修复见 `skills/_shared/worktree_branch_changes.py`（提交 30cac9d），单测 12 passed |

## 需求实现映射（8/8）

| # | Requirement | 实现证据 |
|---|-------------|----------|
| 1 | 存活探针是观测通道，不产生清理候选 | `skills/and-localenv-govern/scripts/lib/scan.ps1:529`（[禁止] 写 candidates/skipped/unknown）、`scan.ps1:260-261`（orphans/probe 独立字段）、`scripts/lib/report.ps1:489-491`（「孤儿候选（只观测，不删除）」节）、`SKILL.md:91`（只建议禁止删除义务） |
| 2 | 三态判定与信号取或 | `scripts/lib/probe.ps1:12-21`（八路路由单一权威清单）、`probe.ps1:329-331`（任一路命中→alive）、`probe.ps1:338-340`（全空无 marker→undetermined，不直接判 orphan） |
| 3 | 探针失败降级为 undetermined | `probe.ps1:51-53`（「查不到」与「查不了」分账注释）、`probe.ps1:332-334`（失败路由→undetermined 且附失败路由清单）、`scan.ps1:659-662`（失败路汇总进 probe 摘要） |
| 4 | A 档精确签名判定孤儿 | `probe.ps1:227-263`（marker 白名单：`.arkcli-managed-skills.json`/`skills\teamai`/`settings.json [teamai] Hook dispatch`/`state.json+bin` 四出处）、`probe.ps1:319-322`（marker 短路：仅无命中时探测）、`probe.ps1:335-337`（marker 命中→orphan 附出处）、`references/cleanup-standards.md:363-382`（三态序 + 白名单表 + 精度纪律） |
| 5 | 扫描面与深度 | `scripts/lib/config.ps1:194-196`（四容器默认 + ProbeDepth=1）、`scan.ps1:533-536`（读参 + 深度下限）、`scan.ps1:554-568`（仅目录枚举，depth 1/2）、`scan.ps1:595-596`（超限记「未判定」） |
| 6 | 体积懒加载与全局预算 | `scan.ps1:612-635`（只对 orphan 结算；预算为 0 全部未结算；耗尽记「未在预算内结算」且整轮继续）、`scan.ps1:188-198`（`robocopy /L` 采样）、`cleanup-standards.md:397`（全局预算语义） |
| 7 | 报告与建议箱承载 | `report.ps1:489-530`（孤儿候选节：三态/八路列/marker 出处/体积或未结算）、`report.ps1:246-282`（第六类 `orphan-app` 信号，独立计数不挤占 unknown-large）、`report.ps1:646-673`（账本 orphans 可选键留痕，历史行可读）、`SKILL.md:56-58`（三入参）、`SKILL.md:89-92`（六类信号 + 两条新义务）、`docs/user-guide/ops-skills-manual.md:101-102` |
| 8 | 探针与未知发现的判据边界 | `scan.ps1:529`（各自成节、互不写入）、`scan.ps1:595-596`（探针超限保留 undetermined，与 unknown 丢弃语义相反）、`scan.ps1:606-610,652`（declared 声明状态标注）、`cleanup-standards.md:387`（深度两级封顶） |

## 场景覆盖（21/21）

三态矩阵、信号取或、失败分账、marker 白名单、短路优化、采集单轮缓存、深度两级、体积预算耗尽、建议箱独立配额、账本向后兼容等场景由以下断言组覆盖（12 套件全绿基线：probe 42 / scan 152 / artifacts 127 / config 78 / integration 114 / docs-consistency 71 等）：

- `tests/probe.test.ps1`：P1.1–P1.5（八路契约）、P2.1–P2.4（归一化合并）、P3.1（单轮一次采集）、P4.1–P4.7（失败与无命中分账）、P5.1–P5.11（判定矩阵：命中优先/失败优先/marker）、P6.x（marker 白名单逐项与非白名单不命中）
- `tests/integration.test.ps1`：I11.5–I11.15（report-only 端到端：产物四件、孤儿候选节、清理动作列表为空、suggestions.json 未被读取作为动作输入）、I12.1–I12.4（耗时回归 ≤3s 且与文件数解耦）
- `tests/scan.test.ps1`：depth 1/2 枚举、超限保留 undetermined、预算 0/耗尽、declared 标注
- `tests/artifacts.test.ps1`：账本行五字段、schema 不变、孤儿候选节表头与副作用告警、orphan-app 不挤占配额（A14/A15 系列）
- `tests/docs-consistency.test.ps1`：SKILL.md 三入参、标准正文八路路由名/三态/marker/probe_budget_seconds、手册孤儿候选

## Finding 分组

### CRITICAL

（无——未发现任何引用 `<file>:<lines>` 证据的 CRITICAL。）

### WARNING

（无。）

### SUGGESTION

1. **npm-global 采集器的 prefix 推导依赖 shim 同目录布局**：`probe.ps1:79-85` 以 `Split-Path -Parent (Get-Command npm).Source` 推导全局 `node_modules` 位置，隐含「npm shim 与全局包根同目录」的官方布局假设。非标准布局机器上会命中 L83-85 的显式抛错，走失败路降级 `undetermined`（不误判 orphan，符合 §九 失败纪律）。本机已实测 8 包命中（change 任务 6.4 核对）。**判定：记账继续，不构成缺陷；如未来出现非标准布局机器再评估。**

## 判定

带 `<file>:<lines>` 证据的 CRITICAL 为 0，按 `delivery` 档判定：**继续闭环**（推送、部署与分层测试）。
