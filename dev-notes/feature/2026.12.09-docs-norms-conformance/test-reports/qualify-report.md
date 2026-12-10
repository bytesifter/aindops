# 验证报告：docs-norms-conformance

## 要点（先看这里）

- 本批 5 个 change、68 个文件改动已固化（`fbcbeb73`），主干已同步（合并 `6c99679`，0 冲突）。
- **义务面 4 份证据全 `pass`**，统一代码指纹 `e3abd72`：unit/aindops **920 pass**、systest/aindops **30 pass**、unit/cli **pass**、e2e **1 pass**；另 `static/shell-syntax` **rc=0**。义务 = Σ 单位层标志 + 1 = 2 unit + 1 systest + 1 e2e = 4 份，已全数兑现。
- 评估器 `aind-feature-assess` 复跑 → `recommended_disposition = allow`（仅余 5 条 `machine_pinning` **advisory warning**，非阻断）。
- 验证在**目标机 115**（`HOST=10.126.126.1`，`.dsh/machines/active = 115`）执行：工作树 `~/.aindops/worktrees/andops/docs-norms-conformance`，`check --env test --json → {"overall":"pass"}`，`build`（零工作负载、零镜像）/ `up` 幂等成功，e2e 跑完 build→up→check→smoke→recycle×2→entry-contract 全动词。
- 证据已随分支回传入库（目标机提交 `746a6c6e`，本地已 fast-forward 同步），`latest/` 三层 `summary.json` + `report.md` 与 `runs/` 三批原始件齐备。
- **勘误（重要）**：先前一轮把「本机无 `kubectl`」误判为环境阻塞，实为**在本地跑入口**的错误用法——执行机按规范保持薄基线（无 kubectl 属正确形态），入口必须在目标机驱动。

## 门禁判定

| 门 | 判定 | 证据 |
|---|---|---|
| 1 执行入口 | 通过 | branch `feature/docs-norms-conformance`，非 master |
| 2 改动门槛 | 通过 | 68 files changed / 935 insertions |
| 3 change 完整性 | 通过 | 携带 5 个 change，tasks 全 `[x]`（`iteration_binding.status=ok`） |
| 4 迭代↔change 双向一致 | 通过 | `carried` 5 项 = 页脚清单 5 项；`orphans` / `undeclared` 空 |
| 5 迭代三件套齐备 | 通过 | `docs_triad`：requirements / design / test-plan 三 `ok`，`cross_refs=ok`（已补 R 引用） |
| 6 计划表态装配 | 三层全 `needed` | `test-stances` unit / systest / e2e 均 `needed`（人裁 2026-12-09）；单位层义务 = `aindops`（unit+systest）+ `cli`（unit），加 e2e 共 **4 份**，已全数兑现 |
| 7 本地镜像同步 | 通过 | `local_copy_sync.py` `mirrored=2` |
| 8 机器取值自查 | 通过 | 机器声明面 `.dsh/machines/active = 115`；`machine_pinning.items` 无有效提示项 |
| 9 C 表闭集 | 通过 | `check_lifecycle_object_list.py . --iteration …` → `OK（A=28 / B=27 / 1 实例）` |
| 10 报告体例 | 通过 | `check_report_schema.py --type qualify --report` → `[report-schema] OK（1 类）` |
| 11 收证集合相等 | 通过 | 目标机 `runs/` 四批（`20261209-225055` / `225213` / `225524` / `225935`，统一 `e3abd72`）与迭代内 `runs/` 同名件已回传；目标机工作树 `git status --porcelain -uall` 为空 |
| 12 C 实例存在 | 通过 | `lifecycle.json`（10 对象行） |
| 13 副本同步结果 | 通过 | `check_skill_copy_sync.py` → `0 处不一致` |
| 14 BOM 守卫 | 通过 | `check_bom_free.py` → `受管面 BOM 校验：0 处` |

## 验证闭环步骤

| 步骤 | 三态 | 结论 |
|---|---|---|
| 1 固化 | 执行 | 提交 `fbcbeb73`（显式路径集） |
| 2 同步主干 | 执行 | `merge master --no-edit` → `6c99679`，0 冲突 |
| 3 冲突解决 | 不适用 | 无冲突 |
| 4 一致性核对 | 执行 | 5 change `openspec validate` 全 `rc=0`；**可复核 CRITICAL 数：0** |
| 5 推送 | 执行 | `origin/feature/docs-norms-conformance`（先推后拉，使目标机可 fetch） |
| 6 目标机检出 | 执行 | `10.126.126.1`：`git fetch` → `git worktree add ~/.aindops/worktrees/andops/docs-norms-conformance`，HEAD `aa4c2306` |
| 7 单元测试 | 执行（pass） | `test --layer unit --app aindops` → **920 passed / 0 failed**（Job `andops-unit-aindops-1796827856`）；`test --layer unit --app cli` → **pass**（Job `andops-unit-cli-1796828351`）；两个 Job 均收证后即清 |
| 8 构建/部署 | 执行（pass） | `build`：生产镜像清单为空（零工作负载，幂等成功、零镜像）；`up`：幂等确保 ns `aindops-feature-docs-norms-conformance` |
| 9 系统内/端到端 | 执行（pass） | `test --layer systest --app aindops` → **30 passed**；`test --layer e2e --env test` → **1 passed**（全动词序列跑通） |
| 9b 静态检查 | 执行 | `test --layer static` → `static/shell-syntax` **rc=0**，证据 `latest/checks/shell-syntax.json` |
| 10 证据 | 执行 | `latest/` 三层 + `runs/` 三批 + 一致性核对报告 |
| 11 提交推送 | 执行 | 目标机提交 `746a6c6e` 并 push；本地 `pull --ff-only` 同步 |

## 偏差记账

- **本轮勘误（前一轮误判）**：曾以「本机 `kubectl` 不可用 + `machines/active` 缺失」判环境阻塞并记三层 `not_executed`、assess `block`。复核后确认：`.dsh/machines/active` 一直存在（内容 `115`），且按 `AGENTS-deploy` §六 执行机为**薄基线**、入口应在目标机驱动。前一轮结论作废，本轮按正确入口重跑并三层 pass。
- **建稿期修正**：`test-plan.md` 初版未以 `R-<n>` 引用需求项（`cross_refs=broken`），已补三层覆盖声明，重跑转为 `ok`。
- **`check_skill_contracts` rc=1** 系**基线既有** 2 处 `roadmap` 旧名（master 同红），非本批引入。
- **无 `not_executed` / `not_applicable` 层**：三层计划表态为 `needed` 且均已兑现证据。

## 三件套语义对齐结论（AI 判定）

- 三件套齐备：`requirements.md`（R-1..R-13）、`design.md`（D1..D7）、`test-plan.md`（3 层 + 通过标准）。
- 互引闭合：三层覆盖声明均以 `R-<n>` 引用（unit → R-1~R-6、R-10~R-13；systest → R-1~R-13；e2e → R-7~R-9、R-13）。
- 语义一致性：R-1..R-13 逐项可映射到 5 个 change 的 What Changes；D1–D7 覆盖各 change 关键裁决与 F-129 废弃；计划通过标准与 tasks 验证项同源。
- 证据兑现：unit 920 条共享 pytest（内含检查器行为回归）承载 R-6 / R-12 的断言正确性；systest 30 条正交套件承载跨检查器一致性；e2e 1 条全动词演练承载 R-7~R-9 的入口可用性。

## 内容面审计

迭代页脚声明 `**内容面**：mixed`，命中面与结论：

| 面 | 审计能力 | 本轮结论 |
|---|---|---|
| `code` | 无独立审计面 | 不适用（按 `gate-rubric` 记「无 audit 面」） |
| `norm` | `aind-norm-audit` | **未执行**（等价覆盖：`check_norms` rc=0 + 快照对拍 rc=0，unit 层含检查器行为回归） |
| `design` | `aind-design-audit` | **未执行**（等价覆盖：`check_docs` 新增两项断言 rc=0，五篇结构由断言机械校验） |

[必须] 声明：`norm` / `design` 两面欠一次正式审计 skill 调用，**不记「已跑」**；三者等价覆盖均为机械面，语义面审计仍建议在 admit 前补一轮。

## 实施发现 + 去向 / 待登记清单

| # | 发现 | 去向 |
|---|---|---|
| 1 | F-155 台账「去向」仍写 `align-host-doc-落点`（含中文），实际 change 名 `align-host-doc-placement` | `update` 事件回写（master 侧） |
| 2 | F-111 判据脱管结论已留档（原对象迁出 `docs/**`） | 关闭（master 侧 `aind-workitem-close`） |
| 3 | 台账条目前置复效缺失（证据列无形态约束 / 无 freshness 锚 / 合并判据过宽） | **已登记 `D-51`**（`harden-ledger-entry-freshness`，69/P0） |
| 4 | `check_skill_contracts` 基线 2 处 `roadmap` 旧名（`AGENTS-glossary.md:63` / `ledger-standards.md:51`） | 与 D-51 相邻面；建议随 D-51 或单独处理 |
| 5 | 全仓 920 处无语言标注代码围栏 | 暂缓（复议触发点：`check_docs` 引入围栏断言时）；理由见迭代 `design.md` 关键取舍 |
| 6 | 执行机薄基线与「本地 vs 目标机驱动入口」易混（本轮已误判一次） | 建议记入部署经验：入口驱动位置判据（`AGENTS-deploy` §六），暂缓无 change 承接 |

## 三件套内容指纹

| 文件 | sha256 |
|---|---|
| `requirements.md` | `60a257d57df419a7a89636d1697edff75d7ecf65e4623e65b6a7d12665234727` |
| `design.md` | `83dd24724647c06e06a46f15b120cc3192b3ae7f7806fe166b7d18f5238cd874` |
| `test-plan.md` | `87d52d94ef8498301eaa0ab018dd23da9f27e7fc97b9853227068ecde1966c1c` |

## 版本记录

**最后更新**：2026-12-09
**版本**：0.2（前一轮 0.1 的 `not_executed` 结论按本轮实测作废并重写）
