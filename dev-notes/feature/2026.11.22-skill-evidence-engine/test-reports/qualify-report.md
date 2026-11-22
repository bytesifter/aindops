# 验证报告 skill-evidence-engine

- 时间：2026-11-22 12:15:00
- 分支：feature/skill-evidence-engine
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards 2.x（本迭代同步修改过 §三 前置门与 §7.1）
- 代码指纹：4115d07839b1333fe52611fbf8048f05c64b7de8c36558b3f4c26f5d02214b95（口径 b04fd26ff859）

## 要点（先看这里）

- 本轮验证：门禁全绿（`allowed=true`），unit 2 单位 669 例全过、static shell-syntax rc=0；systest/e2e 按声明面表态 `not_needed`。
- 证据：unit（andops / cli，`latest/unit/`）+ static（`latest/checks/shell-syntax.json`）+ runs 原始件已回传迭代目录。
- 需要你处理：F-78 承接面（台账无承接，规划先行）；执行位假红建议登记。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes` 判定 5 个 change 全 complete；`phantom=skill-evidence-engine` 单列不阻断 |
| 迭代解析 / 三件套齐备 | 解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 实测四项全 ok |
| 形态声明 / 复核结果 | 未声明 | 代码迭代不声明纯文档豁免，三件套照旧受约束 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 镜像 2–9 件；`check_skill_copy_sync` rc=0 |
| 环境快照 | 101（解析自 `.dsh/machines/active`，解析时刻 2026-11-22 12:00） | 目标机执行位 ssh，`check --json` overall=pass |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning` 字段为空（advisory） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 4 个提交（实施 / 三件套 / phantom 修复 / 分隔符与表态） |
| 2. 同步主干 | 执行 | merge master `a95cbf21`（含 F-143 登记） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：1（已修，见 `test-reports/consistency-report.md`） |
| 5. 推送 | 执行 | `origin/feature/skill-evidence-engine` = `4321c10d` |
| 6. 检出 | 执行 | 目标机 worktree `/root/.andops/worktrees/andops/feature/skill-evidence-engine` |
| 7. 单元测试 | 执行 | andops 669/669 pass；cli pass |
| 8. 构建/部署 | 执行 | `build` 零清单幂等；`up` 幂等建 ns `andops-feature-skill-evidence-engine` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（test_units 未声明 systest 层；零工作负载无用户场景） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}`、`latest/checks/shell-syntax.json`、`runs/` 两轮已回传 |
| 11. 提交并推送 | 执行 | 证据提交 `4321c10d` 已推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 9 | systest / e2e 未执行 | 计划表态 `not_needed` 且非空理由（`AGENTS-test.md` §1.3） |
| 步骤 4 | CRITICAL-1 `ledger-standards.md:98` 与实现不一致 | 带 `<file>:<lines>` 证据；已修（§9.1 改「append 即渲染」，版本 0.4.0→0.5.0） |
| 前置门 | 迭代清单原文用顿号分隔，引擎只拆逗号 → 双向一致误判孤儿 | 已修（`read_iter_declaration` / `_at` 拆分隔符加「、」）；属本迭代内修 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-skill-evidence-engine | R-1~R-7 全覆盖：R-1/R-2→D1/D2/D3；R-3/R-4→D5；R-5→D6；R-6→D8；R-7→D7 | 对齐 | 每条 R 均能在 design 决策表找到对应决策，needed 层（unit）的通过标准在 test-plan 明确 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.22-skill-evidence-engine | code | 不适用（无 audit 面） | 不适用 | — |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| F-144（待登记） | F | 迭代清单分隔符只覆盖逗号 / 全角逗号，顿号分隔被当单一 change 名，致双向一致误判「孤儿 + 声明了没做」 | 已在本迭代修（`worktree_merge_check.py`），建议 master 侧登记后随本 change 关闭 |
| F-145（待登记） | F | `deploy.sh check` 的 kubectl 判据是**执行侧**判据；本机跑得「目标机未就绪」假红，报告无执行位字段 | 建议在 `verify-standards` §九 报告体例「环境快照」行增「执行位」；或登记为独立 change |
| —（承接面） | F | F-78 台账为「待修且无承接」，本迭代规划先行实施 | admit 归档时手工补关或 master 侧补承接三段 |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 85（andops） | — | — | 无 |
| systest | — | — | — | 未执行（表态 not_needed） |
| static | — | — | — | 无 |
| e2e | — | — | — | 未执行（表态 not_needed） |

## 图例（optional）

- 短把手：`<迭代>` = `2026.11.22-skill-evidence-engine`；`<change>` = 该分支携带的五个 change。
