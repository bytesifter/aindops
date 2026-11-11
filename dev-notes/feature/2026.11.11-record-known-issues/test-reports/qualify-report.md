# 验证报告 feature/record-known-issues

- 时间：2026-11-11 16:52:00
- 分支：feature/record-known-issues
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：`and-feature-qualify/references/verify-standards.md` v2.7
- 代码指纹：`042c99f02b8beb62d2aecb4aac8f8611453189424cf7195c51b537599bd25576`

## 要点（先看这里）

- 本轮验证：三个 change 全部 complete（12/12 + 6/6 + 22/22），门禁 `allowed=true`，无阻塞项。
- 证据：unit 双层 pass（andops 349/349、cli 114 例 112 过 2 skipped）；静态检查 `shell-syntax` rc=0；systest/e2e 按计划显式豁免。
- 需要你处理 / 异常：2 条 WARNING（历史工件「12 行」表述过时、表头同日二次改动未刷新文字）+ 1 条 SUGGESTION（报告模板缺「内容面审计」节，已登记 `F-07`）。

## 门禁判定

| 项 | 判定 | 理由 |
|---|---|---|
| change 完整性 | `record-known-issues` complete(12/12)；`backfill-known-issues` complete(6/6)；`migrate-self-host-face-to-dsh` complete(22/22) | `--completeness-only` 三态均为 `complete`，无需人判放行 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 四项全 `ok`（含 R-4/R-5/R-6 与 D6/D7/D8 的互引） |
| 形态声明 / 复核结果 | 未声明（`pure_doc.declared=null`、`review=not_declared`） | 本轮改 `skills/` 与 `cli/src`，按 `AGENTS-docs` §1.8 从严，全三件套照走 |
| 本地镜像同步 | 已同步（`mirrored: 0`，目标仅 `.dsh/skills`） | `local_copy_sync.py` 本次 0 处需镜像；镜像目标已收敛为单宿主 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 改动已提交：`4c7eca5`（面迁移）、`8c23553`（CLI 与硬编码）、`388da0e`（证据重产）；工作树干净 |
| 2. 同步主干 | 执行 | `git merge master` → `Already up to date`（分支基点为本地 master `f973215`） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；明细见 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/record-known-issues` = `388da0e` |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/feature/record-known-issues`（复用既有工作树，`git pull --ff-only`） |
| 7. 单元测试 | 执行 | `unit/andops` **pass**（349/349）；`unit/cli` **pass**（112/114，2 skipped）；同指纹 `042c99f0…` |
| 8. 构建/部署 | 不适用 | 零工作负载项目（空镜像清单），无运行时产物；判据 `AGENTS-deploy` §七③ |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest` / `e2e` 均 `not_needed`（无接口与部署面变化） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}/summary.json` + `latest/checks/shell-syntax.json`（rc=0），全部同指纹 |
| 11. 提交并推送 | 执行 | 本报告与一致性核对报告提交并推送至同分支 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 10（证据） | 同迭代三次重产：`7ecfb65…` → `042c99f…` | 任务勾选提交（`openspec/changes/**`）改变被测树指纹；旧证据按 `AGENTS-test` §3.2 判 `stale`，重跑即愈（最终两份 unit 与 static 与新树同指纹） |
| 步骤 7（执行姿势） | 101 上首次用 `for l in "unit --app andops"` 未加引号，分词致 `cli` 跑两次、`andops` 未跑 | 属跨缝命令构造缺陷（已登记 `F-12`）；改逐条显式调用后补齐，最终双层证据齐备 |
| 步骤 10（S0） | `and-env-ready` S0 曾 FAIL（manifest `cliVersion=0.1.0` ≠ 源 0.2.0） | manifest 与代码版本对齐后 S0 PASS（“manifest 与本地副本一致，版本一致 0.2.0”） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-record-known-issues | R-1/R-2/R-3 → D1–D5；R-4/R-5/R-6 → D6/D7/D8 → `unit: needed` + 守卫/静态/表自检为通过标准 | 对齐 | 六条需求各有决策承接；`unit` 层义务由 `cli`（114 例）与 `andops`（323 pytest + 出证 349 例）证据兑现，通过标准全部落到可判定命令 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 |
|---|---|---|---|
| 2026.11.11-record-known-issues | `code` | 无（`code` 面按 SKILL 不调用审计 skill） | 按页脚声明，无需审计；本小节为 `SKILL.md:61` 的要求，模板尚缺该节（已登记 `F-07`） |

## 图例

- 短把手：`<迭代>` = `dev-notes/feature/2026.11.11-record-known-issues/`；`<change>` = 本迭代承载的三个 change 之一。
- `<file>:<lines>` = 可直接复核的位置；无位置证据一律显式标注。
