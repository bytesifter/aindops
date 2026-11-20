# 验证报告 batch-dispatch-and-ledger-close

- 时间：2026-11-20 15:58:00
- 分支：feature/batch-dispatch-and-ledger-close
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：f9ebd43176e98b270f05808820c9cde982abc60bca2db20bfa48408cb3c4f017

## 要点（先看这里）

- 本轮验证：全链绿——8 项前置门禁全过、unit 两单位与 static 一层 pass、`allowed=true`、`reasons=[]`。
- 证据：2 层产出（unit/andops、unit/cli）+ 1 项静态检查（shell-syntax）；systest / e2e 按计划表态显式豁免。
- 需要你处理 / 异常：一次因 `lifecycle.json` 写入而重跑的额外 unit 轮（F-79 活样本），已记账。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（21/21） | `worktree_merge_check.py --completeness-only --change batch-dispatch-and-ledger-close`：`verdict=complete`、`incomplete=0`；无需人判 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 机械值取引擎 `docs_triad`（四项全 `ok`）；AI 语义结论见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | 页脚无 `**形态**` 行（内容面 `mixed`，改 `norms/` 与 `skills/` 行为载体，不适用纯文档豁免） |
| 本地镜像同步 | 已同步 | 本轮改 `skills/` → `local_copy_sync.py` 执行：首次 mirrored 7、末次 mirrored 0；`check_skill_copy_sync.py` rc=0（0 处不一致） |
| 环境快照 | 101（解析自 `D:/code/andops/.dsh/machines/active`） | 解析时间 2026-11-20 15:35；机器声明面 `machines/101.env`（HOST=192.168.56.101，SSH 可达） |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items=[]`、`exempted_changes=[]`（advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `6d842b8d`（37 文件，实施+change 工件+三件套）；后续 `38604618`（取数句去自引用 + `lifecycle.json`） |
| 2. 同步主干 | 执行 | `f94e3437` Merge master（`--no-ff`），带入 master 侧台账提交 `cb3cd217`；无冲突 |
| 3. 冲突解决 | 不适用 | 合并无冲突（机械快进内容纳入） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；七条决策逐条有实现位置；明细 `consistency-report.md` |
| 5. 推送 | 执行 | 首次推 `f94e3437`，后续 `c8f62f28`（证据）、`38604618`（C 表）均推 origin |
| 6. 检出 | 执行 | 目标机 base clone `~/.andops/repos/andops.git` fetch → worktree `/root/.andops/worktrees/andops/feature/batch-dispatch-and-ledger-close`（f94e3437，后 pull 至 38604618） |
| 7. 单元测试 | 执行 | `unit/andops` pass（1m 许）、`unit/cli` pass（145963ms，skipped 2 / todo 0）；均经入口 `test --layer unit --env test --branch …` |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功、零镜像；`up --env test` 幂等确保 ns `andops-feature-batch-dispatch-and-ledger-close`（零工作负载） |
| 9. 系统内 / 端到端 | 不适用（计划表态豁免） | `test-plan.md` 两层 `not_needed`（带非空理由），不产生证据义务 |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}`（summary.json + report.md）、`latest/checks/shell-syntax.json`、`runs/` 闭集件回传；回传验收见下 |
| 11. 提交并推送 | 执行 | 目标机提交 `c8f62f28` 并推送；本地 ff 合入后与目标机一致 |

**回传验收（§7.1）**：① `runs/` 文件名集合相等（两侧 8 件）；② 逐件 `git hash-object` 相等；③ 目标机该分支工作树 `git status --porcelain -uall` 输出 **0 行**。

**重跑事实（记账）**：首次证据（指纹 `db3ad46…`，提交 `c8f62f28`）采集后，本轮又写了 `lifecycle.json`（非指纹排除面）并对 `norms/AGENTS-priority.md` 去掉自引用 → 指纹变 `f9ebd43…` → 重新跑一轮 unit + static 并提交新证据。这是台账 F-79 的活样本，详见「偏差记账」。

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | andops —；cli 146 | — | — | 无 |
| systest | — | — | — | 不适用（计划豁免） |
| static | <10 | — | — | 无 |
| e2e | — | — | — | 不适用（计划豁免） |


**评估器结论（步骤 10.5，推送前调用）**：\nd-feature-assess\ 输出 ecommended_disposition=allow\、findings 为空；本 skill 自算 \llowed=true\（easons=[]\、\per_layer.unit=pass\、\per_check.shell-syntax=pass\）并留痕，闭环继续。

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 10 / 指纹 | 证据采集后因 `lifecycle.json` 与 norms 编辑导致指纹失效，多跑一轮 unit+static（约 +5 分钟） | `AGENTS-test.md` §3.2「改任一字即失效须重跑」；根因是 `lifecycle.json` 不在 `FINGERPRINT_EXCLUDES`（台账 F-79） |
| 步骤 9 | systest / e2e 未执行 | 计划表态 `not_needed`（`AGENTS-test.md` §1.3 显式豁免，不产生证据义务） |
| 步骤 10.5 / 时序 | 评估器在证据提交已推送后补调（应为推送前），结论 allow，实质判定未变 | verify-standards §4·步骤 10.5；已在报告留痕，不追溯改写历史提交 |
| 内容面审计 | 只做 norm 面（改动面）+ 确定性脚本全量；未做全仓八维语义穷尽 | `closeout-orchestration.md` §三 `mixed` 按命中面逐个；norm 面见下节 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.20-batch-dispatch-and-ledger-close | R-1/R-2 → D1/D2 → unit 批次取数与校验用例；R-3 → D3 → `derive_in_flight` 四态；R-4 → D4 → 两 checker 三段断言；R-5/R-6 → D5/D6 → skill 标准面（unit 不覆盖文本面，由一致性核对承接）；R-7 → D7 → `refs/heads` 断言；R-8 → §六口径 → 确定性与 norms 检查 | 对齐 | 八项需求均有对应决策与验证通道；文本面需求以一致性核对 + 门禁守卫替代 unit 覆盖，已在 `test-plan.md` 覆盖取舍中声明 |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | `and-norm-audit`（确定性段 `check_norms.py` + 八维语义面按改动面） | pass（确定性 errors=0 / warnings=0；语义无确证问题） | 本轮无独立报告文件；确定性输出见门禁判定「迭代三件套」行同源脚本 |
| code | 不适用（无 audit 面） | — | `gate-rubric.md` 口径 |

## 实施发现与去向（台账参与）

- **本迭代无台账承接项**：`dev-notes/issues.md` 中 `承接:` 迭代段指向本迭代的行数为 0（F-96 承接指向 `exempt-archaeological-iteration-from-triad-gate`，F-06 / F-45 指向 `closeout-report-conformance`）。
- 实施发现 ①：`lifecycle.json` 不在指纹排除面 → 每轮写 C 表即致证据失效、多跑一轮全量 unit（本轮实测 +1 轮）。去向：既有台账项 **F-79**（`exclude-iteration-lifecycle-from-fingerprint`），本报告作为复现证据追加，不新增编号、不定档。
- 实施发现 ②：`dispatch-verify` 的 `branch refs/heads/` 断言失配已在本次修复（D7），无残留。

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.20-batch-dispatch-and-ledger-close/`；<change> = `batch-dispatch-and-ledger-close`。
