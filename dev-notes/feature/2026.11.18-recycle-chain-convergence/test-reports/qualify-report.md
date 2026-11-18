# 验证报告 feature/recycle-chain-convergence

- 时间：2026-11-18 20:50:00
- 分支：feature/recycle-chain-convergence
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards.md 2.9
- 代码指纹：507b72f90c5b991082c5df166cca5be0a78d53736ad6b6426e93844ab11eeeee（fp7 = 507b72f）

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；两条 change 的修复经真机验证生效（同步收证即删 Job 现场复核 ns 内 Job=0；recycle 新判据随 e2e recycle×2 演练真机首验无回归）。
- 证据：3 层产出（unit 2 单位 513+117 例 0 失败、static 声明检查 rc=0、e2e 整项目 1 份 pass；systest 计划表态豁免）+ runs 回传 9 件三项验收全过。
- 需要你处理 / 异常：无阻断；实施发现 2 条新缺陷已带去向（见偏差记账与「实施发现 + 去向」），均记账继续。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete ×2（人判放行 1 条幽灵条目） | `fail-closed-recycle-execution-side` 6/6、`cleanup-static-job` 5/5（`worktree_merge_check --completeness-only` verdict=complete）；携带集引擎另报 `recycle-chain-convergence`（unknown 0/0，source=branch）——人判**非真实 change**（openspec/changes/ 无该目录，分支名启发式误报），按 2026.11.16-governance-trust 先例放行；F-78 在册 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 初跑因 README 缺旧式 `**分支**` 页脚判 mismatch（见偏差记账 #1），补行后引擎 `iteration_status=ok`、`docs_triad` 四项 ok；判据 `AGENTS-docs.md` §1.8 |
| 形态声明 / 复核结果 | 未声明（review=not_declared） | 非纯文档迭代（改 deploy/ 代码），三件套与测试义务照常 |
| 本地镜像同步 | 不适用(本轮未改 skills/) | 改动面 = deploy/deploy.sh + deploy/tests/ + deploy/README.md + openspec/ + dev-notes/（verify-standards §二.7） |
| 环境快照 | 101（解析自 `.dsh/machines/active`，2026-11-18 20:05 前后读取） | `AGENTS-deploy.md` §九 机器指针；目标机 root@192.168.56.101，kubectl 在 /usr/local/bin/kubectl |
| 机器名硬编码自查 | 命中 2 条(1 条 dated) | 引擎 `machine_pinning`：cleanup-static-job/proposal.md:5（dated=true，历史事实形态不提示）；fail-closed/tasks.md:16（dated=false）——自查结论：该条为**宿主机执行环境事实**（Git Bash/WSL），非目标机机器取值，不构成违例，不改写（advisory 非阻断，`AGENTS-deploy.md` §九） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | dd7e5439（实现 + 契约测试 + README 契约句 + 两 change 工件 + 迭代目录三件套）；018d5690（lifecycle 取证前落位） |
| 2. 同步主干 | 执行 | merge master（497f250b）→ c07091d0，ort 零冲突；master 侧同窗提交台账/治理报告与 F-49 生成物（master 侧业务） |
| 3. 冲突解决 | 不适用 | 零冲突（ort 自动合并） |
| 4. 一致性核对 | 执行 | **可复核 CRITICAL 数：0**；明细落 `test-reports/consistency-report.md`（携带集重取 = 2 条真 change + 1 条 F-78 幽灵放行） |
| 5. 推送 | 执行 | push -u origin rc=0（[new branch]）；随后 lifecycle 提交二次推送（76437408..018d5690） |
| 6. 检出 | 执行 | 101：bare fetch + `worktree add -b` rc=0，HEAD=018d5690；ensure-ready `check --json --env test` → `{"overall":"pass"}`（参数序缺陷见偏差记账 #2） |
| 7. 单元测试 | 执行 | async 三件顺序：andops-unit-andops-507b72f9 **pass 513/0**、andops-unit-cli-507b72f9 **pass 115+2skip/0**；双 collect OK |
| 8. 构建/部署 | 执行 | build 零清单幂等 OK；up 幂等建 ns OK；`check --json` pass |
| 9. 系统内 / 端到端 | 执行 | systest：计划表态 `not_needed`（skills/ 零改动）→ 无证据义务；e2e：**pass 1/1**（全动词演练 build→up→check→smoke→recycle×2 + 宿主侧 entry-contract 全绿，含本轮新场景 (5-k)/(5-l)/(7-e)/(13-i)）；static：`test --layer static` rc=0（shell-syntax，同步 Job 真机走 F-83 新路径） |
| 10. 证据 | 执行 | latest/** + runs/** 回传本地；三项验收全过（① 9=9 ② 逐件 SHA256 9/9 相等 ③ 目标机清理后 `porcelain -uall` = 0 行）；R-3 现场复核：ns 内 Job = 0 |
| 11. 提交并推送 | 执行 | 证据 + 本报告随本提交入库（test-reports/ 在指纹排除面，fp 保持 507b72f），推送紧随 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | —（async 路径 timing.submit_at=null，elapsed 未产出） | — | — | 无 |
| systest | — | 240 | — | 计划豁免，未执行 |
| static | — | — | — | — |
| e2e | —（summary 无 timing 字段） | — | — | 无 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门禁/迭代解析 | 初跑 README 缺旧式 `**分支**` 页脚 → 引擎 `resolve_iteration` 判 mismatch → `iteration=null` → 计划表态与证据根目录失联（「已扫描 0 个证据根目录」）；补页脚行后全链恢复 | 引擎页脚权威（worktree_merge_check resolve_iteration）vs `AGENTS-docs.md` §1.8「分支行已删除」——**规范-引擎漂移**，登记实施发现 #1（verify-standards §八 记账+继续） |
| 步骤 6 ensure-ready | `check --env test --json`（标准文档形态）就绪时**零输出**：主解析器遇 `--env` 即 break，`verb_check` 的 `--json` 只认 `$1` 精确匹配 → AM_JSON 置位失败静默降级文本；换 `check --json --env test` 取得读面 | verify-standards §八 记账+继续；登记实施发现 #2（`verb_recycle:1558` 有同款兜底先例） |
| 门禁/携带集 | 幽灵条目 `recycle-chain-convergence`（unknown 0/0） | F-78 在册；人判放行（先例 governance-trust），留痕于 consistency-report.md |
| 门禁/机器取值自查 | 2 条命中（1 dated 不提示）；tasks.md:16 非机器取值 | advisory 非阻断（`AGENTS-deploy.md` §九）；自查结论留痕于门禁判定表 |
| C 表维护 | job / test-evidence 行未随本轮追加，留待 admit T2 追加 | F-79 指纹自指缓解：lifecycle 于取证前落位（018d5690）后不再编辑；admit T2 追加为先例（20261116-130618） |
| 全程 | git 提交时 CRLF→LF 告警反复出现 | F-26 在册噪音，无害（`core.autocrlf=true` 且无 `.gitattributes`） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.18-recycle-chain-convergence | 全覆盖：R-1/R-2 → D1–D3 → (5-k)/(5-l)/e2e recycle×2；R-3 → D3′/D4 → (7-e)/(13-i) + 现场复核 Job=0；R-4 → D5 → 离线 pass=198；R-5 → README 逐句比对 | 对齐 | 每条 R 项均有技术决策与可判定通过标准，且证据已兑现；无缺口明细 |

## 内容面审计

> 按迭代页脚 `**内容面**` 路由（closeout-orchestration §三）：本轮取值 `code`。

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| code | 不适用（无 audit 面） | 不适用 | 按 `norms/AGENTS-code.md` 既有纪律开发；机器判定按 gate-rubric 口径记「不适用（无 audit 面）」 |

## 实施发现 + 去向 / 待登记清单

| # | 发现 | 去向 |
|---|------|------|
| 1 | 迭代身份解析引擎仍依赖旧式 `**分支**` 页脚（缺失即 mismatch → 计划/证据面失联），与 `AGENTS-docs.md` §1.8「分支行已删除」漂移 | 拟立 `align-iteration-branch-footer`（交 admit 登记；修法二选一：引擎补声明制解析 / 规范恢复页脚，需裁决） |
| 2 | `verb_check` 的 `--json` 只认 `$1` 精确匹配，标准形态 `check --env <env> --json` 静默降级文本（就绪时零输出） | 拟立 `fix-check-json-arg-position`（同款兜底一行修，先例 `verb_recycle:1558`；交 admit 登记） |
| 3 | C 表 qualify 期 job/evidence 行追加与证据指纹自指（本轮以「取证前落位 + admit T2 追加」缓解实操一遍） | F-79 已在册（66 分 P1），无需新行；排批证据 +1 |

## 图例

- 短把手：<迭代> = `2026.11.18-recycle-chain-convergence`；<change> = `fail-closed-recycle-execution-side` / `cleanup-static-job`。
