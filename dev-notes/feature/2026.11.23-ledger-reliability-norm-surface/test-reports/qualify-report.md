# 验证报告 feature/ledger-reliability-norm-surface

- 时间：2026-11-23 21:15
- 分支：feature/ledger-reliability-norm-surface
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10（本轮同步修订）
- 代码指纹：deb11185ef7a977fb99dbe7c004a540bdf7699269dc1177a60cc32b4dd684b56

- entry_fingerprint：`{"branch":"feature/ledger-reliability-norm-surface","worktree":"D:/code/andops/.agents/worktrees/ledger-reliability-norm-surface","host":"desktop","session":"session-17b828cf-49b2-4e30-a5b9-83a52c7f35a1"}`

## 要点（先看这里）

- 本轮验证：全链绿——机械门禁终版复判 `allowed=true`（reasons=0）、4 change 一致性核对可复核 CRITICAL=0、norm 内容面审计 0 CRITICAL（4 项当场修复）、static `shell-syntax` rc=0 同指纹 `deb1118`。
- 证据：static 1 项（声明面强制）+ 一致性核对报告 + 本报告；unit / systest / e2e 按计划表态 `not_needed`（理由非空），无证据义务。
- 需要你处理 / 异常：规范-引擎漂移三实证（`**分支**` 锚）与 4 项残留问题进「实施发现」待登记；runs 首轮批次回传基面缺失记 not_executed（偏差记账）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | align 5/5、converge 3/3、dedupe 6/6、fix 3/3（`--completeness-only` 逐个报数，incomplete=0）；`openspec validate --all` 4 passed |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值全 ok、`iteration_binding.status=ok`（携带集 4 ↔ 声明 4 双向一致，orphans / undeclared 空）；显式 `--iteration` 传入（见偏差记账 1） |
| 形态声明 / 复核结果 | 未声明 / not_declared | 纯文档白名单 = docs/ articles/ dev-notes/；本轮 diff 含 `norms/`、`skills/`（产品本体），不适用豁免，三件套照建（README「说明」） |
| 本地镜像同步 | 已同步 | 本轮触及 skills/：`local_copy_sync.py` 三轮（5+1+2 件）→ `.dsh/skills`；末次 `check_skill_copy_sync.py` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 目标机 `192.168.56.101`（`.dsh/machines/101.env`）；`env: auto`（`.dsh/andops.yaml`）；解析时间 2026-11-23 20:45 |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items=[]`、`exempted_changes=[]`；环境快照已留痕（上两行） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `f72c1bec`（四 change 主体 33 files）→ `60bb78db`（一致性报告 + 注记锚）→ `cffdd051`（C 表定稿）→ `f666e3ea`（norm 审计修复 10 files）；工作区干净 |
| 2. 同步主干 | 执行 | `git merge master --no-edit`：already up to date（master @ ab5ff933 = 建树点） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0（4 只读代理逐 change 对照；dedupe 1 条流程粒度 CRITICAL 经判据锚裁决降级记账）；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/ledger-reliability-norm-surface` new branch @ `60bb78db` → `cffdd051` → `f666e3ea`（三次推送全部 rc=0） |
| 6. 检出 | 执行 | 101 目标机 base clone fetch + `git worktree add /root/.andops/worktrees/andops/feature/ledger-reliability-norm-surface` @ `60bb78db`，随分支快进至 `f666e3ea` |
| 7. 单元测试 | 不适用 | 计划表态 `unit=not_needed`（理由非空：零程序面改动，checker 脚本不在触碰面内）——无证据义务 |
| 8. 构建/部署 | 不适用 | 零镜像清单无 build 对象；执行载体由 static Job（`andops-static-shell-syntax-*`）承担；`ensure-ready`：`check --json` = `{"overall":"pass"}` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest` / `e2e` 均 `not_needed`（理由非空）；**声明面强制 static**：`test --layer static` 三轮 rc=0（`1ebee884` → `6930359f` → 终版 `deb1118`，随 C 表 / 审计修复提交重取），Job 收证即清 |
| 10. 证据 | 执行 | `latest/checks/shell-syntax.json`（rc=0、指纹 `deb1118`、scheme `b04fd26ff859`）+ `runs/20261123-211235-deb1118/checks/shell-syntax/`（json + rc）+ `runs/20261123-210718-6930359/`（过程留档）；blob 对账 3/3 全等、集合相等（本轮 = 终版批）；另 `consistency-report.md` |
| 11. 提交并推送 | 执行 | 本报告 + 证据随分支提交后推送（见 git log） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 6-10（解析路径） | 规范 §1.8 已删除迭代页脚 `**分支**` 锚（「迭代与 worktree / 分支多对多」），但入口 `deploy.sh iter_dir`（:275-319）与 `worktree_merge_check.py` 仍按 `**分支**` 页脚解析——首次 `test --layer static` 拒跑（「页脚缺失，[禁止] 静默复用」）、引擎记 `iteration_status=mismatch` note | 改走 `EV_ROOT` + `EV_LATEST` 显式沙箱（AGENTS-test.md §3.2 合法路径之二，deploy.sh:332 双段显式短路迭代解析）；漂移本体进「实施发现」1 |
| 门 11（runs 回传） | 首轮批次（`20261123-210152-1ebee88`）目标机沙箱清理后补拉失败（基面已消失）——终版批次 blob 3/3 全等、集合相等按本轮口径成立；首轮过程留档缺失 | 门 11「无法比对记 not_executed + 原因，[禁止] 伪造绿」；根因 = 本 skill 编排顺序失误（清理先于补拉），见偏差记账 4 |
| C 表取证时序 | `lifecycle.json` 不在指纹排除面（F-79 同族），C 表 / 审计修复每次提交翻指纹 → static 证据重取两轮（1ebee884→6930359f→deb1118） | 先例口径「C 表定稿提交后重取终版证据」；终版同指纹闭环 |
| 一致性核对 #4 | dedupe design「三处各一提交」声明 vs 四 change 合一单提交 f72c1bec | 核对代理按机械判据报 CRITICAL；编排裁决降级——判停锚 = 「实现 vs 声明冲突的可复核位置」，本条为流程粒度声明且核对代理自评「无内容性缺失」；ledger-standards §九 独立提交义务对台账事件面成立（6 条 dispatch 各自提交实测） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → 通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.23-ledger-reliability-norm-surface | R-1/R-2/R-5 → §1.8 回写 / layout 补图 / 关闭归口收敛 → checker rc=0 + 通读断言；R-3/R-4/R-6 → 残留 grep 断言（`[可]`=0、复述句=0、指针在位）；R-7 → 验证报告对照表 + precommit / 双 checker rc=0 | 对齐 | needed 层为空（三层表态豁免）；静态机器判定面全兑现（shell-syntax pass 同指纹 + 四守卫全绿 + openspec validate 4 passed）；七项通过标准逐条留痕于 tasks.md 实测记录 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.11.23-ledger-reliability-norm-surface | norm | and-norm-audit（收窄范围至本轮改动面 + 直接引用面） | 0 CRITICAL；4 WARNING + 4 SUGGESTION——4 项当场修复（AGENTS-docs 3.10 / AGENTS-priority 0.4 元数据 bump、§1.8 顶层分类学补常驻面 `ledger/` `raw/`、dev-notes/README.md 总账补列、ledger-standards §六 残留降 §1.8 指针、ledger-contract 三处 `../../norms` → `../../../norms` 深度纠错）；3 项超范围转「实施发现」登记候选 | 本节（审计 agent JSON 结论已转录；八维度全开文件核验，指针目标存在性、§六.8 Q1 迁移方向、引擎判据与实现对齐均验证通过） |

## 实施发现 + 去向 / 待登记清单

| # | 发现（一句话） | 证据指针 | 建议类型 | 去向 |
|---|---|---|---|---|
| 1 | 规范-引擎漂移：§1.8 已删迭代页脚 `**分支**` 锚（声明多对多、无绑定），但 `worktree_merge_check.py`（iteration mismatch note）与 `deploy.sh iter_dir`（:275-319 页脚不符即拒跑）仍强依赖该锚——本轮以显式 `--iteration` / EV_ROOT 沙箱绕行 | `norms/AGENTS-docs.md:143` vs `deploy/deploy.sh:275-319`、`skills/_shared/worktree_merge_check.py` iteration 解析段；本轮三轮实测 | F（现状不对） | and-workitem-register 登记（与 F-115 同域不同对象） |
| 2 | `LEDGER_TEMPLATES` doc_header 渲染模板仍引「AGENTS-priority.md（v0.2）」，实际已 0.4——台账投影文件头版本引用漂移（本轮改 priority 版本即暴露） | `skills/_shared/scripts/ledger/ledger.py:781` vs `norms/AGENTS-priority.md` 尾元数据 | F | and-workitem-register 登记（修复涉 ledger.py 代码，unit 表态另评） |
| 3 | 台账参与口径复述残留：`skills/and-feature-admit/SKILL.md:69`（整句「台账不是准出 / 准入的必选项」）、`skills/and-workitem-grade/SKILL.md:50`（「定级不是门禁…不参与准出 / 准入」）+ skills 域非三档模态 `[可]` 两处（`skills/and-workitem-dispatch/SKILL.md:62`、`skills/_shared/templates/reports/qualify.md:34`）——F-116 / F-136 同族扩展 | norm 审计 dimension 3/4 findings（admit SKILL.md:69、grade SKILL.md:50、dispatch SKILL.md:62、qualify.md:34） | F | and-workitem-register 登记 |
| 4 | C 表闭集存量红 17 处：`dev-notes/feature/2026.11.22-docs-restructure/lifecycle.json` objects[14-17] 等 `next_action: "-"` 不在 B 表（本轮第 9 门实测，master 同款存量） | `skills/_shared/tests/check_lifecycle_object_list.py` 输出（2026.11.22-docs-restructure 17 行） | F | and-workitem-register 登记（存量治理，修法或豁免口径待裁） |
