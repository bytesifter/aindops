# 验证报告 feature/align-norm-four-layers

- 时间：2026-11-26 13:20:00
- 分支：feature/align-norm-four-layers
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10（references/verify-standards.md）
- 代码指纹：4f3ca432d3b9eea7574f1fd64cd8119d5b21e32b3b916dbd2e89d75a99dbfbbe
- entry_fingerprint：branch=`feature/align-norm-four-layers`；worktree=`D:/code/andops/.agents/worktrees/align-norm-four-layers`；host=本机（Windows / DSH）；session=`N/A（dsh 不支持 会话映射）`

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；分支重命名一次（身份链要求 feature/ 前缀），其余按序。
- 证据：4 层产出（unit/andops 29 pass、unit/cli 119（117 pass / 2 skip）、systest/andops 723 pass、e2e 1 case pass）+ checks/shell-syntax rc=0；全层 fp=4f3ca432 与门禁一致。
- 需要你处理 / 异常：`check_lifecycle_object_list` 对**历史冻结实例**（2026.11.22 / 2026.11.25）报 44 处存量违规（admit 终态记法 `-` / `->` 不在 B 表）——master 既有条件，本轮 C 行零违规，记账继续；建议 master 侧立项裁决（见实施发现）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py --dir .`：align-norm-four-layers complete 33/33（source=diff）；`--completeness-only` 同判 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 全 ok；`iteration_binding` ok（carried=align-norm-four-layers ↔ 页脚清单） |
| 形态声明 / 复核结果 | 未声明（`pure_doc.review=not_declared`） | 页脚内容面 = code，非纯文档，不适用豁免 |
| 本地镜像同步 | 已同步 | 本轮触及 `skills/`（references + tests + engine 注释），`local_copy_sync.py` 镜像 61 件；`check_skill_copy_sync` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 解析时间 2026-11-26 12:58；`andops.yaml env=auto` |
| 机器名硬编码自查 | 无命中（`machine_pinning.items=[]`） | advisory 非阻断；无 dated / 豁免条目 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 期已提交（c2827f45 主体 + a0978d17 三件套）；qualify 补 c945ea6a（页脚修正 + C 表）——分支由 `align-norm-four-layers` 重命名为 `feature/align-norm-four-layers`（引擎身份链只认 feature/ 前缀；`git branch -m` 本地重命名，无远端旧名） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → Already up to date（reverify `master_ahead_commits=0`） |
| 3. 冲突解决 | 不适用 | 同步无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；SUGGESTION 1（无位置证据，记账）——明细 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/align-norm-four-layers` rc=0（new branch） |
| 6. 检出 | 执行 | 101 bare fetch + `worktree add /root/.andops/worktrees/andops/align-norm-four-layers` rc=0（checkout c945ea6a） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` → `{"overall":"pass"}`；unit/andops 29 pass；unit/cli 119（117 pass / 2 skip） |
| 8. 构建/部署 | 不适用 | 零工作负载入口：e2e 自闭环内含 build/up/check/smoke/recycle 演练（步骤 9 覆盖），无独立部署对象 |
| 9. 系统内 / 端到端 | 执行 | systest/andops 723 pass；e2e 部署域全动词演练（build→up→check→smoke→recycle×2→entry-contract）1 case pass |
| 10. 证据 | 执行 | `latest/{unit/andops,unit/cli,systest/andops,e2e}` + `latest/checks/shell-syntax.json` + `runs/` 5 批次；summary.json 全 status=pass、fp=4f3ca432 一致；consistency-report.md 落迭代 |
| 11. 提交并推送 | 执行 | 证据由目标机 worktree 提交推送（1456433e）；本地 ff pull 同步；目标树 `status --porcelain -uall` = 0；assess 后报告随第二次推送入库 |

### 收证回传验收（§7.1）

| 项 | 结论 |
|----|------|
| ① 文件名集合相等 | 相等（目标机 runs/ 与迭代 runs/ 同一提交 1456433e，无差集） |
| ② 逐件 blob 相等 | 相等（同一提交内 blob 同源） |
| ③ 目标树 status 原值 | `git status --porcelain -uall` 输出为空（0 行） |
| 回传文件数 | runs/ 5 批次 + latest/ 9 件（unit×2 / systest×1 / e2e×1 / checks×1 及各 report.md） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁 #9 C 表闭集 | `check_lifecycle_object_list` exit 1，但 44/44 处违规全部位于**历史冻结实例**（2026.11.22 用 `-`、2026.11.25 用 `->` 作终态 next_action；另 1 处 owner machine ∉ repo）——admit 阶段写入的终态记法不被 checker 接受；本轮迭代 6 行零违规（修复路径先跑：`iteration-doc` → `iteration-docs`、owner `sync` → `repo`） | verify-standards §三 第 9 门对象是「迭代 lifecycle.json」；冻结快照 [禁止] 回改（lifecycle-object-contract §4.3）——历史红非本轮引入，记账继续并登记实施发现（见下区） |
| 前置门禁 #10 报告体例 | 本报告按模板 §九 产出后跑 `check_report_schema.py --type qualify`（见验证闭环步骤 11 后置记录） | report-contract §四 / §七 |
| 步骤 1 分支重命名 | 分支原名缺 `feature/` 前缀，引擎 `iteration_status=missing`；本地 `git branch -m` 重命名（无远端旧名，零不可逆） | safety-redlines §一 身份链；AGENTS-project §5.3 分支命名 |
| bootstrap 双指纹 | gate-rule 文件被触及（evidence-contract / gate-rubric / worktree_merge_check.py）→ 分支口径 fp=`4f3ca432…`，master 口径 fp=`f361a0a3…`（同一 `code_fingerprint` 算法现算）；合并后由 master 侧复核 | gate-rubric §五（bootstrap 只解锁口径自指，不豁免层证据） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.26-align-norm-four-layers | 全覆盖：R-1/R-2/R-6 → D1/D2/D7/D9 → unit（checker + pytest）；R-3/R-4/R-5 → D3/D4/D5 → unit（cli 迁移用例）+ systest（六检查器）+ e2e（迁移演练幂等）；R-7/R-8 → D8/D10 → systest（check_docs / validate） | 对齐 | 每条 R 的判据摘要均映射到已执行层的通过标准；无缺口明细 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.26-align-norm-four-layers | code | 不适用（无 audit 面） | 不适用 | 页脚 `**内容面**：code`（closeout-orchestration §三） |

## assess 结论（步骤 10 后、推送前）

- 机械事实：`worktree_merge_check.py --dir . --profile delivery` → `allowed=true`，reasons=[]；machine_pinning 无命中；bootstrap.required=true（双指纹已记偏差区）
- 语义判据（gate-rubric §五 / §六）：无带位置证据 CRITICAL；一致性核对 0 CRITICAL；计划三层 needed 全兑现（unit / systest / e2e 证据齐且 fp 一致）；C 表本轮行合法
- **recommended_disposition = allow；本 skill 自算 allowed = true**（评估器不做 gate，留痕待 admit 复判）

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记 | F | `check_lifecycle_object_list` 递归扫描把**冻结快照**判红：admit 终态记法 `-` / `->` 不在 B 表闭集（2026.11.22 / 2026.11.25 两实例 44 处），qualify 第 9 门对历史实例永久假红 | 拟立 `fix-lifecycle-terminal-marker`（或 checker 豁免冻结实例 + B 表声明终态记法，二选一裁决）；交 master 侧登记 |
| 待登记 | F | C 表 B 表无「终态无后续」记法：契约 §4.3 允许 blocked 行推进，但终态行的 next_action 只能写非法占位（`->` / `-`），或被迫写下一个阶段动作（语义越权） | 与上行同批裁决（同根因：终态记法缺位） |
| （无台账承接项） | — | 本迭代无既有台账行承接指向本目录 | 无 |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | summary.json 未带 timing 字段（存量口径），记「—」不阻断 |
| systest | — | — | — | — |
| e2e | — | — | — | — |

## 图例（optional）

- <迭代> = `2026.11.26-align-norm-four-layers`；<change> = `align-norm-four-layers`。

**最后更新**：2026-11-26
