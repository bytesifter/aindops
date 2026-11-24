# 验证报告 converge-fingerprint-exclude-face

- 时间：2026-11-23 20:58:30
- 分支：feature/converge-fingerprint-exclude-face
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9（references/verify-standards.md）
- 代码指纹：a1dce33（scheme 0bb77c301f39——本轮 change 交付的新排除面口径）
- entry_fingerprint：branch `feature/converge-fingerprint-exclude-face` · worktree `D:\code\andops\.agents\worktrees\converge-fingerprint-exclude-face` · host `LAPTOP-54A5IK37` · session `session-17b828cf-49b2-4e30-a5b9-83a52c7f35a1`

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；`judge allowed=true`（reasons/notes 全空）、`and-feature-assess` findings 空且 `recommended_disposition=allow`。
- 证据：3 层产出（unit 2 单位 789 用例、systest 1、static 1）+ e2e 表态豁免；bootstrap 双指纹通道就绪（required=true，触碰 `worktree_merge_check.py`）。
- 需要你处理 / 异常：无阻断项；unit/cli 首轮 flaky fail（超时型）重跑 pass 记因；实施发现 2 条带去向（判定器迭代反查滞后声明制、C 表 checker 扫历史冻结快照）+ 准出中经人裁决补入 D6（入口 iter_dir 声明制兼容，F-02 前置）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py`：6/6，phantom 空 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok（显式 `--iteration`，见偏差记账 1）/ R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 全 ok（judge-gate.json 机械值）；表态段 unit=needed / systest=needed / e2e=not_needed 正确消费（judge per_layer：unit pass / systest pass / e2e skipped） |
| 形态声明 / 复核结果 | 未声明 | 页脚无 `**形态**` 行（内容面 code，非纯文档） |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored=2（本轮改 `skills/_shared/` 两文件）；门 12 `check_skill_copy_sync.py` rc=0 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 2026-11-23 20:29 解析；`HOST=192.168.56.101`（§九 机器声明面口径） |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items=[]`（judge-gate.json；advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 8 提交链 71840e61→44dbc9d1（立项 / 实现 / 判定留痕 / 三件套 / C 表 / 核对报告 / D6 修复） |
| 2. 同步主干 | 执行 | `merge master --no-edit` 零冲突（f5fccd6b；master 侧仅台账/事件流——排除面行为符合预期） |
| 3. 冲突解决 | 不适用 | 无冲突（ort 策略自动完成） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0（明细落 consistency-report.md；openspec-verify-change 语义三维） |
| 5. 推送 | 执行 | `push -u origin` 建远端分支（0da55f76）+ 两次增量（d6c31b3c / 44dbc9d1） |
| 6. 检出 | 执行 | skill 直驱目标机 git：base clone fetch + worktree add（detached 快进至 44dbc9d1） |
| 7. 单元测试 | 执行 | unit/andops pass（672/672，69s）· unit/cli pass（115+2 skipped，269s；首轮 fail 为 flaky，见偏差记账 3） |
| 8. 构建/部署 | 执行 | build 幂等成功零镜像产出（零工作负载）；up 幂等建 ns `andops-feature-converge-fingerprint-exclude-face` |
| 9. 系统内 / 端到端 | 执行 | systest/andops pass（29/29，116s）；e2e not_needed（表态豁免，judge per_layer=skipped） |
| 10. 证据 | 执行 | latest/**（4 面 summary+report）+ runs/** 14 件回传入库；static/checks/shell-syntax.json rc=0；门 11 ①集合相等 ②blob 全等 ③目标机 porcelain=0 |
| 11. 提交并推送 | 执行 | 见本报告随验证产物提交推送（产物必达） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门 4 迭代解析 | 判定器 `resolve_iteration` 反查 mismatch（声明制新格式无 `**分支**` 页脚行）→ judge 以显式 `--iteration` 传参执行 | verify-standards §二第 7 门编排注记；引擎滞后缺口（F-02 / F-10 同域）不阻断本轮——显式传参是 CLI 声明合法路径（`--iteration`「调试 / 测试可直接给」） |
| 步骤 7 unit/cli | 首轮 fail（1 用例「forget / update 自动登记」35.9s 超时型 null!==0）→ 重跑同指纹 pass | 记账 + 继续（verify-standards §七「某层失败记 fail 重取」）；flaky 判据 = 与本轮改动面（skills/norms/deploy.sh）零交集 + 同指纹两轮结论相反 |
| 步骤 10 收证回传 | 目标机 latest/** 与 runs/** 由入口直写工作树（untracked）→ 回传后目标机清理（移除 + 构建生成物 restore）判据③ porcelain=0 | AGENTS-test.md §3.2「证据不入工作树」判据 + §7.1 回传验收 ③ |
| 准出中 scope 补入 | 入口 `iter_dir()` 兼容声明制（D6，用户裁决）：本轮 unit 取证被 F-02 缺口挡住（入口读已废除 `**分支**` 页脚 fail-closed 拒跑） | verify-standards §四「任务需超出 spec 的工作 → 呈报扩 scope 并询问」——人裁决修；工件已补记（design D6 / tasks 3.3 / proposal Impact） |
| 准出中缺陷自修 | D6 首版引入尾随空格泄漏进 EV_ROOT 路径（证据落 `exclude-face /test-reports`）→ 44dbc9d1 修复重取；误落目录已清 | AGENTS-test.md §3.2 取证落点义务；flaky 与路径缺陷均以「重取即愈」处置 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.23-converge-fingerprint-exclude-face | 全覆盖：R-1（记账面出树）→ D1/D5 → unit 通过标准（排除行为用例 672 全绿）；R-2（单一权威）→ D2/D3 → unit parity 用例 + systest checker 套件；e2e=not_needed 与 proposal「无运行时产物」一致 | 对齐 | 三件套由 change 工件机械派生（and-iteration-draft），链路逐项可追溯；表态经人确认 |

## 内容面审计

> 按迭代页脚 `**内容面**` 路由（判据 = `closeout-orchestration.md` §三）：`code` 面记「不适用（无 audit 面）」。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.23-converge-fingerprint-exclude-face | code | 不适用 | 不适用（无 audit 面） | — |

## 实施发现 + 去向 / 待登记清单

> 交接面：本区是 `and-feature-admit` 关闭台账条目的输入。台账承接行：F-93 / F-79（`承接: 2026.11.23-converge-fingerprint-exclude-face/...`）——本轮进展 = 实现完成、四层证据全绿，待 admit 关闭。

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记（新 F） | F | 判定器 `resolve_iteration`（`worktree_merge_check.py:704-757`）仍以页脚 `**分支**` 行为反查确认依据，声明制新格式 mismatch → judge 的 iteration/计划/证据寻址退化（本轮以显式 `--iteration` 绕开；与 F-02 入口面同域不同文件） | 暂缓（下一轮修订判定器迭代身份链时；登记归 master 侧 and-workitem-register） |
| 待登记（新 F） | F | `check_lifecycle_object_list.py` 递归扫历史 `lifecycle.json`，`2026.11.22-docs-restructure` 冻结快照 17 处命中（lifetime 与 A 表不一致 / `next_action: "-"` 自由值）——契约 §4.3 禁止回改归档快照，checker 缺「仅校活跃实例」判据 | 暂缓（下一轮 checker 判据修订时；登记归 master 侧） |
| 既有 F-02 | F | 本轮以 D6（iter_dir 声明制兼容）消解其阻断面（新迭代页脚反查拒跑）；`--iteration` 入参化与判定器同域收敛仍待做 | 更新既有行（master 侧 admit 归档时记因：D6 为其部分前置落地） |
| 待登记（新 F） | F | unit/cli 首轮 flaky fail（「forget / update 自动登记」35.9s 超时型，null!==0；同指纹重跑 pass）——超时边界用例缺退避重试 | 暂缓（下一轮 cli 测试时序硬化时；登记归 master 侧） |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | andops=69 / cli=269 | 240 | andops −71% / cli +12% | 事实性建议：cli 首轮 241s 超时型 fail 重跑后 269s 仍超目标，下轮 change 可评估 worker 并行度（`parallelism` 字段本轮证据已产出） |
| systest | 116 | 240 | −52% | 无 |
| static | <5 | — | — | 无 |
| e2e | — | — | — | 表态豁免未执行 |
