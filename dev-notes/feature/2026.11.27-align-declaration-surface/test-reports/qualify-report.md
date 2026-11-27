# 验证报告 align-declaration-surface

- 时间：2026-11-27 19:35:00
- 分支：feature/align-declaration-surface
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：f55dc22b71f5ea8a3f776537f56e7cf189c5265116038de1d17d26e234520b05

## 要点（先看这里）

- 本轮验证：全链绿，11 步全走完、无阻塞；机械判定 `allowed=true`、`per_layer` 三层全 `pass`、`reasons=[]`。
- 证据：4 类产出（unit 2 单位 / systest 1 / e2e 1 / static 1），全部同指纹 `f55dc22b`、`scheme=aeba16f6acd1`。
- 需要你处理 / 异常：2 条规范面债务（页脚时点、引用锚）已入待登记清单，未在本轮混改（改则翻指纹、须再跑全层）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 三条 change 的 tasks 全勾 23/23（5 + 9 + 9），逐条对应实施记录 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`；`resolve_iteration` 声明制形态确认（`**批次** 2026.11.27`、change 清单 3 条） |
| 形态声明 / 复核结果 | 未声明（`not_declared`） | 引擎 `pure_doc`：`declared=null` / `review=not_declared` / `violations=[]`——本迭代非纯文档迭代 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 三轮累计 mirrored 5；`check_skill_copy_sync.py` rc=0（0 处不一致） |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 机器声明面解析于 2026-11-27T16:56（HOST=192.168.56.101，SSH_USER=root） |
| 机器名硬编码自查 | 无命中 | `machine_pinning`：`items=[]` / `exempted_changes=[]`；advisory 非阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 897807e7：11 改 + 3 change 目录 + 迭代目录（三件套 / lifecycle.json / 一致性报告） |
| 2. 同步主干 | 执行 | merge `origin/master`（无冲突；带入并发批次的 ledger 与 analysis 提交） |
| 3. 冲突解决 | 不适用 | 同步无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；SUGGESTION 1（无位置证据，记账）——明细 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/align-declaration-surface`（cbb10fe9，new branch） |
| 6. 检出 | 执行 | 101 bare fetch + `worktree add /root/.andops/worktrees/andops/align-declaration-surface` rc=0（checkout cbb10fe9） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` → `{"overall":"pass"}`；unit/andops pass、unit/cli pass（同指纹 f55dc22b） |
| 8. 构建/部署 | 不适用 | 零工作负载入口（`deploy/` 空镜像清单）：e2e 自闭环内含 build / up / check / smoke / recycle ×2 演练（步骤 9 覆盖），无独立部署对象 |
| 9. 系统内 / 端到端 | 执行 | systest/andops pass；e2e 部署域全动词演练 pass；static（shell-syntax）rc=0 |
| 10. 证据 | 执行 | `latest/{unit/andops,unit/cli,systest/andops,e2e}` + `latest/checks/shell-syntax.json` + `runs/` 若干批次；summary 全 status=pass、fp f55dc22b；norm 审计报告 `norm-audit.md` 落迭代 |
| 11. 提交并推送 | 执行 | 证据由目标机树提交推送（7c427f96），本地 ff pull 同步；报告随本次提交推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7（首轮） | 引擎 `resolve_iteration` 要求页脚 `**分支**`，而本批迭代 README 按声明制未写该行 → `iteration=None` → 三层证据判 `missing`（假红，扫 0 个证据根） | 用户 2026-11-27 裁决方案 B（修引擎而非补旧字段）；修复 `resolve_iteration` 加声明制放行分支 + 2 用例；回填 change 工件 |
| 步骤 7–9（首轮） | 引擎修复落在测试之后 → 代码指纹由 `36b21aa5` 变 `cd88792`，首轮证据判 stale（视同未执行） | `worktree_merge_check.py` 指纹判据（fail-closed）；处置 = 在新 HEAD 上重跑四层（重跑即愈） |
| 步骤 9（首轮） | `static_checks`（shell-syntax）已声明但首轮未跑 | 评估器 findings `evidence.static_checks=fail`；补跑 `test --layer static` rc=0 |
| 步骤 10 | norm 面审计首个子代理失败无产出 | 收窄范围后重跑成功，报告 `norm-audit.md`（可复核 CRITICAL 0） |
| 步骤 10（体例校验） | `verify-standards.md` §三 行 10 记的命令 `check_report_schema.py --type qualify <路径>` 与实际 CLI 不符（该脚本无位置参数，只有 `--report <路径>`） | 以脚本 `--help` 为准执行 `--report` → rc=0（`[report-schema] OK（1 类）`）；文档口径差记入待登记-5 |
| 步骤 9–10（三轮） | norm 审计两条 WARNING 收口（三处规范页脚 + `AGENTS-docs.md:130` 补 `§1.8` 锚）→ 指纹由 `cd88792` 变 `f55dc22b` → 第三次重跑四层 | 用户 2026-11-27 裁决「现在修」；指纹判据 fail-closed；处置 = 重跑即愈，证据提交 7c427f96 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.27-align-declaration-surface | 全覆盖（R-1..R-5 → D1..D7 → 三层 needed 通过标准） | 对齐 | `test-plan.md` 覆盖取舍节显式列 R-1..R-5 与各层判定面；`design.md` 决策逐条有理由与否决备选；三层均 `needed` 且证据落地 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.27-align-declaration-surface | mixed | `and-norm-audit`（norm 面）/ 不适用（code 面） | pass：可复核 CRITICAL 0；WARNING 2；SUGGESTION 3 | `dev-notes/feature/2026.11.27-align-declaration-surface/test-reports/norm-audit.md` |

code 面按路由记「不适用（无 audit 面）」（判据 `closeout-orchestration.md` §三）。`check_norms.py` 确定性脚本 rc=0（errors=0 / warnings=11，与 master 基线同数，本轮未新增）。审计的两条 WARNING 已于 c1f91133 收口（页脚三处 + `§1.8` 锚），复跑 `check_norms` 仍 rc=0。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| F-02（更新） | F | 入口迭代解析缺口在**引擎侧**同样存在（`resolve_iteration` 要求页脚 `**分支**`）；本轮已给引擎补声明制放行分支，入口 `deploy.sh` 早有同口径，入口侧是否仍需修由 F-02 行承接 | 更新既有 F-02 行：记「引擎侧已修（3359b93d），入口侧待核」 |
| 待登记-1 | F | 三处规范页脚「最后更新 / 版本」未随正文改动更新（`norms/core/AGENTS-docs.md:161`、`norms/core/AGENTS-glossary.md:74`、`norms/flow/AGENTS-test-flow.md:118`） | **本轮已修**（c1f91133：3.11→3.12 / 1.5→1.6 / 1.0→1.1，日期刷 2026-11-27）；无需再登记 |
| 待登记-2 | F | `norms/core/AGENTS-docs.md:130` 新增的文件内引用只写「见本节「迭代身份权威（声明制）」」未给 `§x.y` 锚，违 `AGENTS.md` §六.4 | **本轮已修**（c1f91133：改为「见 §1.8「迭代身份权威（声明制）」」）；无需再登记 |
| 待登记-3 | F | `verify-standards.md:40` 门禁正文内联受管面清单，与 `check_bom_free.py` 的 `MANAGED_DIRS` 两处维护（§六.7 单源风险） | 拟立 `single-source-managed-face-list`（或由 F-146 类 checker 通用化一并裁决） |
| 待登记-4 | F | 11 条既有 `norm-ref-direction` advisory 长期同数滞留（F-178 对象），本轮未新增 | 无需新行，随 F-178 处理 |
| 待登记-5 | F | `verify-standards.md` §三 行 10 的报告体例校验命令与实际 CLI 不符（记 `--type qualify <路径>`，实际 `--report <路径>`，脚本无位置参数） | 拟立 `fix-report-schema-cli-reference`（一行文档修正 + 可选：脚本兼容位置参数） |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 121（andops）/ 267（cli） | — | — | 无 |
| systest | 159 | 240 | -34% | 无 |
| static | — | — | — | 无 |
| e2e | —（summary 无 timing，F-168 既有缺口） | — | — | 无 |

## 图例（optional）

- 短把手：<迭代> = `2026.11.27-align-declaration-surface`；<change> = 本批三条 change（`align-docs-layout-declaration` / `purge-legacy-iteration-identity` / `normalize-utf8-bom-guard`）。
