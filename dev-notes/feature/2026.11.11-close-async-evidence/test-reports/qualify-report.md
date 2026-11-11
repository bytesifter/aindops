# 验证报告 close-async-evidence

- 时间：2026-11-11 23:40:55
- 分支：feature/close-async-evidence
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md v2.7
- 代码指纹：`d391cde53d3e51487bb95fb4f324fa3fa0dbd495dbe06ec1426311d95dc20e6f`

## 要点（先看这里）

- 本轮验证：**unit 2/2 pass；systest 未豁免、fail（28 套件 27 通过 / 1 失败）；e2e 因失败即停未执行**。
- 证据：unit 2 份（andops 349/349、cli 112 通过 + 2 跳过）+ systest 1 份（28/27/1）+ 静态检查 shell-syntax 1 份；e2e 无；共 4 份。
- 需要你处理 / 异常：systest 唯一失败为 F-19（`registry-ui-surface.test.sh` 仍硬编码 `.opencode/machines`）；本轮**未豁免**，故 G3 不放行，分支可推送但不可合并。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行) | 23/24，未完成项 = 6.3 门禁寻址；用户 2026-11-11 指示移交准出阶段（verify-standards §二） |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值；语义面见下「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | `pure_doc.declared=null`、`review=not_declared`（本轮含 `deploy/`、`skills/`、`norms/` 改动，纯文档豁免不适用） |
| 本地镜像同步 | 已同步 | `local_copy_sync` 输出「0 处不一致」 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 提交 5e590764 / 25de106f / 696c04ce；工作区干净 |
| 2. 同步主干 | 执行 | merge origin/master → a44d864d（零冲突） |
| 3. 冲突解决 | 不适用 | 合并无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 0；明细 `consistency-report.md` |
| 5. 推送 | 执行 | 推送至 origin/feature/close-async-evidence |
| 6. 检出 | 执行 | 目标机 101 `~/.andops/worktrees/andops/feature/close-async-evidence`；`git pull --ff-only` 至最新 |
| 7. 单元测试 | 执行 | 异步 unit：andops 349/349 pass、cli 112 pass + 2 skip；均 collect 成功 |
| 8. 构建/部署 | 执行 | `build` rc=0、`up` rc=0（零工作负载、秒级，同步执行） |
| 9. 系统内 / 端到端 | 阻塞（前序失败即停） | systest 异步提交 → wait 退出 1（runner_rc=1）→ collect `status=fail`（28/27/1）；e2e 未执行（verification-pipeline §三） |
| 10. 证据 | 执行 | `test-reports/latest/{unit/andops,unit/cli,systest/andops}/` 双文件 + `runs/` 留档 |
| 11. 提交并推送 | 执行 | 证据提交 ade22f1 并推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁 | 6.3 未完成，人判移交准出阶段 | verify-standards §二「incomplete → 列出 + 交人判」 |
| 第 9 步 systest | 未豁免，按实际 `status=fail` 记账（1/28，F-19） | verify-standards §七「某层测试失败 → 按实际状态记账，继续」 |
| 第 9 步 e2e | 未执行（systest 失败即停） | verification-pipeline §三「失败即停」 |
| 第 8 步 build/up | 同步执行（零工作负载、秒级）；入口未提供异步句柄 | 长动作异步义务的能力缺口，记账不阻断（另见 roadmap 既有待修项） |
| 验证证据 | systest 失败态计数按套件（28/27/1），非 junit 用例计数 | 本轮修正 `derive_verdict`：systest 计数无论 pass/fail 均按 `suites.rc` |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-close-async-evidence | R-1→D1/D4；R-2→D2；R-3→D3；R-4→D1/D4；unit / e2e 覆盖 R-1、R-2、R-4，R-3 由 e2e；systest 为既有义务层（无 R 驱动）但已 `needed` 未豁免 | 对齐 | 四条 R 均有决策承接与可验收判据；systest 的真实红按实际证据记账，未以表态逃避 |

## 内容面审计

- 迭代页脚 `**内容面**：code`；按路由无需调用 article / norm / design 审计 skill。
- 结论：无 findings（内容面审计不适用）。

## 图例

- close-async-evidence 迭代 = `dev-notes/feature/2026.11.11-close-async-evidence/`；change = 本分支携带的 `close-async-evidence`。

