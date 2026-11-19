# 验证报告 workitem-ledger-closure

- 时间：2026-11-19 10:14:00
- 分支：feature/workitem-ledger-closure
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：aa3da8587c7a403b06182a8661035b5822ec6c77e752365a23e35360f13f1664

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；unit 双单位 pass、static rc=0，systest / e2e 按计划表态豁免。
- 证据：2 层 + 1 项静态检查（unit/andops 520 pass、unit/cli 115 pass + 2 skip、shell-syntax rc=0），runs 共 7 批 / latest 3 件，同指纹 `aa3da85`。
- 需要你处理 / 异常：无阻塞；4 条偏差见「偏差记账」（含 F-79 指纹漂移复现与强制重取证一次）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `--completeness-only`：add-workitem-dispatch 16/16、commit-ledger-writes 12/12，incomplete 0；判据 `AGENTS-openspec.md` §六 |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值全 `ok`（判据 `AGENTS-docs.md` §1.8） |
| 形态声明 / 复核结果 | 未声明 / not_declared | 本轮改 `skills/` `norms/` `docs/`，不适用纯文档豁免；引擎 `pure_doc.declared=null` |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 两轮增量（7 → 5 → 1 次），`check_skill_copy_sync` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 2026-11-19 09:37 解析；`check --env test --json` rc=0 |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items = []`（advisory，非阻断；判据 `AGENTS-deploy.md` §九） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 实施提交 `6b8e2a30`（dispatch 16/16）、`d832a022`（落库义务 12/12）、`3a34199d`（4.3 勾选）；另 `34eaf8ad` 为证据期夹具修正 |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → `7627a04c`（合入 d3541b86：retire T2 证据 + F-94/F-95 登记），零冲突 |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；16 项 change 声明逐条机械核对全命中；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/workitem-ledger-closure` → 成功（使目标机可 fetch） |
| 6. 检出 | 执行 | 复用 base clone `~/.andops/repos/andops.git` → `worktree add ~/.andops/worktrees/andops/feature/workitem-ledger-closure`；目标树三次 ff（e807b2af → 5d88013d → 1b40be02） |
| 7. 单元测试 | 执行 | static rc=0 先跑；unit/andops pass 520/520；unit/cli pass 115 + 2 skip（同一指纹 `aa3da85`） |
| 8. 构建/部署 | 执行 | `build`：空清单幂等成功（零镜像）；`up`：幂等确保 ns `andops-feature-workitem-ledger-closure`；`smoke`：ns 与入口存活 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（systest / e2e 各带非空理由，见 `test-plan.md`）；判决不产生证据义务（判据 `AGENTS-test.md` §1.3） |
| 10. 证据 | 执行 | `latest/`（unit×2 + checks/shell-syntax）+ `runs/`（7 批）；回传验收三项：① 集合相等 ✓ ② 逐件 blob 相等 13/13 ✓ ③ 目标机工作树 `status --porcelain -uall` 为空 ✓ |
| 11. 提交并推送 | 执行 | 证据 + 报告随分支提交并再次 push；C 表 `lifecycle.json` 先行提交（见偏差记账 3） |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | —（timing.terminal_elapsed 为 null：共享 runner 未回填 submit 点） | — | — | 无 |
| systest | —（计划豁免未执行） | 240（`parallelism.target_seconds`） | — | 无 |
| static | — | — | — | 无 |
| e2e | —（计划豁免未执行） | — | — | 无 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 首轮 | unit/andops runner rc=1（`test_check_issue_ledger` 正例夹具缺承接格式，被本轮新增断言正确拒绝）；失败现场已收证 `runs/20261119-094327-348dc7b`，修正夹具 `34eaf8ad` 后重取 | verify-standards §八「某层失败 → 证据按实际状态记 `fail` / `not_executed`」，记账继续（`AGENTS-test.md` §3.2） |
| 步骤 7 次轮 | 旧 cli Job `andops-unit-cli-348dc7b9` 未收证（指纹过时）：入口 `test --collect` 主动拒绝「收证与执行树不一致」；由 TTL 7200s 兜底自清，C 表记 `unhandled` | 同 §八；指纹守卫生效（F-83 修复后 collect 已带指纹校验） |
| 步骤 10 | `lifecycle.json`（C 表）不在指纹排除面（F-79 未修），提交后树指纹 `bb4330b2 → aa3da858`，证据整体陈旧一次，被迫重取证一轮 | `AGENTS-test.md` §3.2「证据绑定代码指纹，改任一字即失效须重跑」；F-79 已登记待修 |
| 门禁自查 | 首次 `and-feature-assess` 报 block：声明了 `shell-syntax` 静态检查但无证据；补跑 static 并回传后 `findings: []` → allow | `AGENTS-test.md` §4.4 + assessor `gate-rubric` |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.18-workitem-ledger-closure | 全覆盖：R-1 → D1/D2（单 mode + 流程类型）；R-1 → D3（锁定先于建树）；R-2 → D4（机械核心下沉）；R-3 → D5 + 3.2/3.3（承接列 + checker）；R-4 → D5/D6（落库义务 + 并发三道）；needed 层 = unit，通过标准覆盖 R-2/R-3 全部机械面 + R-1/R-4 的契约与行为验收 | 对齐 | R-4 的行为验收（沙箱 register 落库序列）落在 apply 期用于勾选 4.3，qualify 期以 unit/static 证据 + 契约守卫覆盖；无未映射 R 项 |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| code | 不适用（无 audit 面） | 不适用 | 按 `closeout-orchestration.md` §三：`code` 面无独立审计面；本轮机器判定由 G3 + checker 电池承担 |

## 图例

- 短把手：<迭代> = `2026.11.18-workitem-ledger-closure`；<change> = `add-workitem-dispatch` / `commit-ledger-writes`。
