# 验证报告 session-domain-closeout

- 分支：feature/session-domain-closeout
- 迭代：2026.11.27-session-domain-closeout
- profile：delivery
- 入口指纹：branch=`feature/session-domain-closeout` / worktree=`D:\code\andops\.agents\worktrees\session-domain-closeout` / host=DSH Web GUI（127.0.0.1:51230）/ session=`N/A`（宿主清单多条 dir 相同，无法唯一映射，按 `base_definition.md` §七记因）

## 要点（先看这里）

- 结论：**可合并分支 + 三层证据齐备**。门禁 `allowed=true`，`per_layer={unit:pass, systest:pass, e2e:pass}`，`per_check={shell-syntax:pass}`。
- **四条** change 全 `complete`（12 / 10 / 13 / 9），迭代清单（4 条）与携带集双向一致。
- 目标机 = **115**（`10.126.126.1`，2026-11-28 合并后重跑；首轮在 101）；`check --json` = `{"overall":"pass"}`。
- 两处需人工知悉：① `unit/cli` 首轮 1 例失败、重跑 rc=0（F-170 runner flaky，非本 change 回归）；② 本仓 `static_checks shell-syntax` 由 unit `andops` 载体执行（`test --layer static`）。
- **合并后重跑**：master（`1659f9c0`）并入后代码指纹由 `12f3b71` 变为 `80b7395`，三层证据按计划承诺**全部重取**（`unit 794 / cli 120 / systest pass / e2e 七步 / shell-syntax rc=0`），门禁复判 `allowed=true`。重跑的必要性 = 合并带入 `worktree_merge_check.py`、`check_stray_files.py`、`deploy/deploy.sh`、`cli/test/*`，正是三层测试的覆盖面。

## 门禁判定

| 项 | 判定 | 理由 |
|---|---|---|
| change 完整性 | complete | `worktree_branch_changes.py`：**4 条**全 complete（12/10/13/9），无 incomplete / undecidable |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 四字段全 `ok`；`iteration_binding=ok`（carried **4** / declared **4**，清单于合并后由 3 扩为 4） |
| 形态声明 / 复核结果 | 未声明 | 页脚无 `**形态**：纯文档`；`pure_doc` 未触发 |
| 本地镜像同步 | 已同步 | `local_copy_sync` 三轮（6 / 2 / 1 件），`check_skill_copy_sync` rc=0 |
| 环境快照 | **115**（解析自 `.dsh/machines/active`） | 2026-11-28 读取；`env: auto`（`.dsh/andops.yaml`）。首轮为 101，master 合并带入机器声明切换后改走 115 |
| 机器名硬编码自查 | 命中 2 条（0 条 dated） | `machine_pinning`：`declare-host-capability-slots/tasks.md:31`、`fix-legacy-lifecycle-instances/tasks.md:26`；advisory 非阻断，两条均为**路径/文件指针**表述（非机器名），按 §九 三态口径记「建议改机制表述」，不阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|---|---|---|
| 1. 固化 | 执行 | 本轮改动已全部提交（`a2677932`、`1e9b9599`、`d02fe1b7`、`d2bead8a`、`d6b36080`、`8dfcb5de`、`bce43be9`）；工作区净 |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → `27f11f54`（仅带入 master 侧派发报告，无冲突） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = **0**；前三条 change 见 `test-reports/consistency-report.md`（含 1 条 SUGGESTION：契约 A→B `sync` 悬空，非本轮引入）。第 4 条 `fix-iteration-draft-report-scope` 为合并后新增的文本面 change（改一个标准 + 一个 SKILL 指针），其「工件 ↔ 落地」对拍由 tasks 九条验证行逐条给出，未另出报告 |
| 5. 推送 | 执行 | `origin/feature/session-domain-closeout` 建分支并两次推送（`8dfcb5de` → `bce43be9` → `635d2a3a`） |
| 6. 检出 | 执行 | base clone `~/.andops/repos/andops.git` fetch 后 `worktree add ~/.andops/worktrees/andops/feature/session-domain-closeout` |
| 7. 单元测试 | 执行 | **合并后重跑（115）**：`unit/andops` **794 pass / 0 fail**（fp `80b7395`）；`unit/cli` **120 pass / 2 skipped / 0 fail**（fp 同值）。首轮（101，fp `12f3b71`）为 760 pass + cli 首轮 1 例失败→重跑 rc=0（F-170 runner flaky 定性，非本 change 回归） |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功（零镜像产出）；`up` 幂等建 ns；`check --json` = pass |
| 9. 系统内 / 端到端 | 执行 | `systest/andops` **pass**；`e2e` 部署域七步（build→up→check→smoke→recycle×2→entry-contract）**全过**；`static/shell-syntax` **rc=0** |
| 10. 证据 | 执行 | `latest/{unit/andops,unit/cli,systest/andops,e2e}` + `latest/checks/shell-syntax.json` + `runs/`（首轮 6 批次 + 合并后重跑 3 批次）；首轮经 `635d2a3a` 回传，重跑经 `c6a81859` 回传分支。**收证集合相等复核**（第 11 门）：本地与 115 目标机 `runs/` 逐件比对 = **32 件对 32 件、归一化分隔符后集合相等** |
| 11. 提交并推送 | 执行 | 证据由目标树提交推送（`635d2a3a`），本地 `pull --ff-only` 对齐；本轮报告与 C 实例随本提交推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|---|---|---|
| 步骤 7 / unit/cli | 首轮 1 例失败，重跑 rc=0；失败现场证据同样入库（`runs/20261127-191530`） | `verify-standards.md` §四「执行 / 失败即停」的 flaky 处置先例（F-170 三轮重跑定性）；本 change 未触 `cli/`，定性为 runner flaky |
| 步骤 7 / 门禁面 | 首次未带 `--iteration` 跑门禁，判定面被两条历史迭代（本 change 修其 `lifecycle.json`）污染 | `worktree_merge_check.py` `iteration_binding` docstring：只判本迭代，「顺手改到的其他迭代目录」不得拖入（change `scope-iteration-gates`）；后续全部带 `--iteration` |
| 步骤 10 / e2e | `summary.json` 无 timing 字段、证据目录无原始日志 | F-168 已登记存量缺口；本轮如实记「—」，不伪造 |
| 步骤 10 / systest | 六检查器结果不在 systest 层证据内，另落本报告与 `closeout-assertions.md` | F-167 已登记存量缺口；按计划通过标准要求绑指纹，另见本报告「内容面审计」与下表实测值 |

### 六检查器实测（本轮，master 与树内同跑）

| 检查器 | rc |
|---|---|
| `check_norms.py .` | 0（advisory 11 = 基线同数） |
| `check_skill_copy_sync.py` | 0 |
| `check_lifecycle_object_list.py .` | 0（全仓 29 实例） |
| `check_host_boundary_rows.py` | 0 |
| `check_issue_ledger.py .` | 0 |
| `check_demand_backlog.py .` | 0 |
| `openspec validate` ×3 | 全 valid |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|---|---|---|---|
| 2026.11.27-session-domain-closeout | 全覆盖：R-1..R-4 → D-1..D-5 → unit/systest 通过标准；R-5..R-6 → D-4/D-5 → unit；R-7..R-8 → D-6..D-8 → systest | 对齐 | 八个 R 项均有机械判据（见 `requirements.md`「判据摘要」），且每项在 design「决策摘要」有对应裁决、在 test-plan「通过标准」有落层；三层全 needed 与实测层一致 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|---|---|---|---|---|
| 2026.11.27-session-domain-closeout | mixed | `and-norm-audit`（norm 面）/ 不适用（code 面无独立审计面） | norm 面 pass（阻断 0 / WARNING 1 / SUGGESTION 1）；code 面按 `gate-rubric.md` 记「不适用（无 audit 面）」 | `dev-notes/feature/2026.11.27-session-domain-closeout/test-reports/norm-audit.md` |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|---|---|---|---|
| 待登记-1 | F | 契约 A 表 `generated-file.consumed_by = sync`，B 表无 `sync` 动作——A→B 悬空，校验器只校实例行故长期未发现 | 拟立 `fix-lifecycle-ab-action-dangling`；或并入 D-08 词表收敛批 |
| 待登记-2 | F | `and-feature-assess` 的 `assess.py` 支持 `--iteration` 但调用方易漏传；漏传时判定面被「顺手改到的其他迭代」污染，输出 `block` 假红（本轮实测一次） | 拟立 `default-assess-to-iteration-scope`；同步 `verify-standards.md` §四 步骤口径 |
| 待登记-3 | F | 证据目录 `latest/<层>/` 缺 `junit.xml`（cli 层），失败时无逐用例名 | 拟立 `complete-layer-evidence-raw`（与 F-168/F-167 同族，可合并裁决） |
| 待登记-4 | F | F-170 复现：`unit/cli` 首轮 1 例失败、重跑 rc=0；另有 `FailedMount`（`kube-root-ca.crt not registered`）一轮，疑与并行批 recycle 竞态 | 更新 F-170 证据列（追加本轮两轮实录） |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|---|---|---|---|---|
| unit/andops | —（`summary.json` 无 timing 字段，存量口径） | — | — | 无 |
| unit/cli | —（同上） | — | — | 无 |
| systest | —（同上） | — | — | 无 |
| e2e | —（同上，F-168 已登记） | — | — | 无 |

**最后更新**：2026-11-27
**版本**：1.0.0
