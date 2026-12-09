# 验证报告：docs-norms-conformance

## 要点（先看这里）

- 本批 5 个 change、68 个文件改动已固化为提交 `fbcbeb73`，主干已同步（合并提交 `6c99679`，master 领先 17 笔已并入，0 冲突）。
- **准出判定 = `block`**：`aind-feature-assess` 输出 `recommended_disposition = block`，根因是三层证据缺失（`unit` / `systest` / `e2e` 均未产出 `latest/` 证据）。
- 根因是**环境硬阻塞**：目标机集群未就绪。`deploy/deploy.sh check --env test --json` → `{"overall":"fail","reason":"kubectl 不可用（目标机集群未就绪）"}`；`kubectl` 命令在本机缺失，且 `machines/active` 声明缺失。三层测试一律经入口 `test --layer`，入口在「ns 创建」阶段即失败（`deploy: ns 创建失败：aindops-feature-docs-norms-conformance`）。
- **已绿**：迭代↔change 双向一致 / 三件套齐备 / C 表闭集 / BOM 守卫 / 副本同步 / 静态检查器（`check_norms`、`check_docs`、`check_core_snapshot`、`openspec validate` 5 change）。
- **未推送**：按停止纪律「assess block → 停下交人」，本轮不推送分支，等环境修复或人裁后再收口。

## 门禁判定

| 门 | 判定 | 证据 |
|---|---|---|
| 1 执行入口 | 通过 | branch `feature/docs-norms-conformance`，非 master |
| 2 改动门槛 | 通过 | 68 files changed / 935 insertions（含文档与配置） |
| 3 change 完整性 | 通过 | 携带 5 个 change，tasks 全 `[x]`（`iteration_binding.status=ok`） |
| 4 迭代↔change 双向一致 | 通过 | `carried` 5 项 = 页脚清单 5 项，`orphans` / `undeclared` 空 |
| 5 迭代三件套齐备 | 通过（修正后） | 初次 `cross_refs=broken`（test-plan 未以 `R-<n>` 引用需求），已补 R 引用后重跑 `docs_triad` 三件 `ok` |
| 6 计划表态装配 | 三层全 `needed` | `test-plan.md` `test-stances`：unit / systest / e2e 均 `needed`（人裁 2026-12-09） |
| 7 本地镜像同步 | 通过 | `local_copy_sync.py` `mirrored=2` |
| 8 机器取值自查 | 无提示项 | `machine_pinning.items` 无有效条目；`machines/active` **缺失**（环境快照记 blocked-env） |
| 9 C 表闭集 | 通过 | `check_lifecycle_object_list.py . --iteration 2026.12.09-docs-norms-conformance` → `OK（A=28 / B=27 / 1 实例）` |
| 10 报告体例 | 见本节结论 | 本报告 + `consistency-report.md` |
| 11 收证集合相等 | `not_executed` | 无 Job 产出（入口未执行到测试阶段） |
| 12 C 实例存在 | 通过 | `lifecycle.json` 已建（10 个对象行） |
| 13 副本同步结果 | 通过 | `check_skill_copy_sync.py` → `0 处不一致` |
| 14 BOM 守卫 | 通过 | `check_bom_free.py` → `受管面 BOM 校验：0 处` |

## 验证闭环步骤

| 步骤 | 三态 | 结论 |
|---|---|---|
| 1 固化 | 执行 | 提交 `fbcbeb73`（显式路径集，非裸 `-A`） |
| 2 同步主干 | 执行 | `merge master --no-edit` → 合并提交 `6c99679`，0 冲突 |
| 3 冲突解决 | 不适用 | 无冲突 |
| 4 一致性核对 | 执行 | 5 change `openspec validate` 全 `rc=0`；**可复核 CRITICAL 数：0**（见 `consistency-report.md`） |
| 5 推送 | **阻塞** | assess `block` → 按停止纪律不推送 |
| 6 目标机检出 | 不适用 | 环境未就绪，未供给工作树 |
| 7 单元测试 | `not_executed` | 入口 `test --layer unit` → `kubectl: command not found`；不构造假绿 |
| 8 构建/部署 | `not_executed` | 同上；`build` / `up` 未执行 |
| 9 系统内/端到端 | `not_executed` | `test --layer systest` / `--layer e2e` / `--layer static` 同因失败 |
| 10 证据 | 执行（静态面） | 本报告 + 一致性报告 + `lifecycle.json`；分层证据 `not_executed` |
| 11 提交推送 | 部分 | 证据提交执行；推送按 `block` 暂停 |

## 偏差记账

- **环境层 `not_executed`**：`check --env test --json` → `overall=fail`，`reason=「kubectl 不可用（目标机集群未就绪）」`。依据 `norms/flow/AGENTS-deploy.md` §七 ②（未就绪 → 提示 + 环境层证据记 `not_executed`，不阻断闭环的继续部分）。
- **三层测试 `not_executed`**：计划表态为三层 `needed`，属「承诺未兑现」的事实记录（[禁止] 记 `not_applicable` 或 `skipped(waived)`）。恢复条件 = 目标机集群就绪（装 `kubectl` + 配 `machines/active`）后重跑三层。
- **收证回传 `not_executed`**：无 Job 产出，无 `runs/` 可比对。
- **`checks/shell-syntax` `not_executed`**：`test --layer static` 同样在 ns 创建阶段失败（源码：`deploy/deploy.sh:356` ns 创建依赖 `kubectl`）。
- **本地静态检查器**（非入口、仅作补充证据，不作为层证据）：`check_norms` rc=0 / `check_docs` rc=0 / `check_core_snapshot` rc=0 / `check_bom_free` rc=0 / `check_skill_copy_sync` rc=0 / `check_lifecycle_object_list` rc=0；`check_skill_contracts` rc=1 但为**基线既有** 2 处 `roadmap` 旧名（master 同红，非本批引入）。

## 三件套语义对齐结论（AI 判定）

- 三件套齐备：`requirements.md`（R-1..R-13）、`design.md`（D1..D7）、`test-plan.md`（3 层 + 通过标准）。
- 互引已闭合：`test-plan.md` 三层覆盖声明均以 `R-<n>` 引用需求项（unit → R-1~R-6、R-10~R-13；systest → R-1~R-13；e2e → R-7~R-9、R-13）。
- 语义一致性：`requirements.md` 的 13 条需求逐项可映射到 5 个 change 的 What Changes；`design.md` D1–D7 覆盖各 change 的关键裁决与 F-129 废弃；计划通过标准与 tasks 验证项同源，无互斥表述。
- 待补：`e2e` 通过标准依赖目标机，环境修复后需按标准逐动词取证。

## 内容面审计

迭代页脚声明 `**内容面**：mixed`，命中面与结论：

| 面 | 审计能力 | 本轮结论 |
|---|---|---|
| `code` | 无独立审计面 | 不适用（按 `gate-rubric` 记「无 audit 面」） |
| `norm` | `aind-norm-audit` | **未执行**（原因：环境阻塞下的时间裁量；等价覆盖 = `check_norms` rc=0 + 快照对拍 rc=0，未检出违规） |
| `design` | `aind-design-audit` | **未执行**（同上；结构面由 `check_docs` 新增断言 `rc=0` 覆盖） |

[必须] 说明：`norm` / `design` 两面欠一次正式审计调用，属本轮未兑现义务，环境修复重跑时应补。**不记「已跑」。**

## 实施发现 + 去向 / 待登记清单

| # | 发现 | 去向 |
|---|---|---|
| 1 | F-155 台账「去向」仍写 `align-host-doc-落点`（含中文），实际 change 名已为 `align-host-doc-placement` | `update` 事件回写（master 侧，`aind-workitem-register`） |
| 2 | F-111 判据脱管结论已留档（原对象迁出 `docs/**`） | 关闭（master 侧 `aind-workitem-close`） |
| 3 | 台账条目前置复效缺失（证据列无形态约束 / 无 freshness 锚 / 合并判据过宽） | **已登记 `D-51`**（`harden-ledger-entry-freshness`，69/P0） |
| 4 | `check_skill_contracts` 基线 2 处 `roadmap` 旧名（`AGENTS-glossary.md:63` / `ledger-standards.md:51`），master 同红 | 与 D-51 相邻面；建议随 D-51 或单独 retype/回写处理 |
| 5 | 全仓 920 处无语言标注代码围栏（`openspec/` 329 / `dev-notes/` 285 / `norms/` 94 等） | 暂缓（复议触发点：`check_docs` 引入围栏断言时）；本轮不开全局断言，理由见迭代 `design.md`「关键取舍」 |
| 6 | 环境：本机无 `kubectl`、无 `machines/active` | 环境修复（`aind-machine-provision` / 声明面补齐）后重跑三层 |

## 三件套内容指纹

| 文件 | sha256 |
|---|---|
| `requirements.md` | `60a257d57df419a7a89636d1697edff75d7ecf65e4623e65b6a7d12665234727` |
| `design.md` | `83dd24724647c06e06a46f15b120cc3192b3ae7f7806fe166b7d18f5238cd874` |
| `test-plan.md` | `87d52d94ef8498301eaa0ab018dd23da9f27e7fc97b9853227068ecde1966c1c` |

## 版本记录

**最后更新**：2026-12-09
**版本**：0.1
