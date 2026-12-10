# 验证报告 feature/checker-consistency

- 时间：2026-12-09 22:52
- 分支：feature/checker-consistency
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.11
- 代码指纹：`3bfec0a51208`（三层证据同指纹；首轮失败轮指纹 `3371e717`）

## 要点（先看这里）

- 本轮验证：门禁 `allowed=true`，11 步全走通，分层证据 3 份（unit 2 单位 + systest 1）全绿，无阻塞。
- 证据：unit/aindops（937 例）、unit/cli（128 例）、systest/aindops（30 例）、static/shell-syntax（rc=0）。
- 需要你处理 / 异常：无（首轮 unit 因守卫 omission 误红，已修复并重跑，留痕于偏差记账）。
- 评估器（`aind-feature-assess`）：`recommended_disposition=allow`（引擎 `allowed=true`、`reasons=[]`、`substantive=0`；评估器不做 gate，`allowed` 由本 skill 计算并留痕）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 4 个 change 全 9/14/9/7 任务完成（`worktree_branch_changes.py`：complete） |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（`2026.12.09-checker-consistency`） |
| 形态声明 / 复核结果 | 未声明 | 页脚无 `**形态**`；非纯文档迭代（`pure_doc.review=not_declared`） |
| 本地镜像同步 | 已同步 | `local_copy_sync` 镜像 14 件 + 修复轮 2 件；`check_skill_copy_sync` rc=0 |
| 环境快照 | 115（解析自 `.dsh/machines/active`，2026-12-09 22:35） | 判据 `./norms/flow/AGENTS-deploy.md` §九 |
| 机器名硬编码自查 | 豁免（指针主题） | `machine_pinning.items=[]`、`exempted_changes=[extend-machine-pin-scope]`（`via=name`）；advisory 非阻断 |
| gate-changing bootstrap | 双指纹留痕 | 本轮触碰门禁引擎 `skills/_shared/worktree_merge_check.py`：分支口径 fp `3bfec0a5120866006b9241325f11ca8c0deedb1db95cd99b5a7603a0f674ec96` / master 口径 fp `0a19f46df832ae206586ce46b41e24712f6af03119a2b9c91dcc650b00f50ba4`；合并后由 master 侧复核（判据 `verify-standards` §七 bootstrap） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 工作区干净；本轮改动已在 `67577000` / `5d66e268` / `e5c1b4b2` / `a5a336f3` / `0b399488` |
| 2. 同步主干 | 执行 | `git merge master --no-edit` 干净（master 领先 6 提交，仅台账面） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/checker-consistency`（含 `0b399488` 修复） |
| 6. 检出 | 执行 | 目标机 base clone `~/.aindops/repos/andops.git` → worktree `~/.aindops/worktrees/andops/feature/checker-consistency`（reset 至 `0b399488`） |
| 7. 单元测试 | 执行 | unit/aindops pass（937 例，29s）；unit/cli pass（128 例，26s） |
| 8. 构建/部署 | 执行 | `check --json` pass；`build` 零清单幂等成功（零镜像）；`up --env test` 幂等建 ns `aindops-feature-checker-consistency` |
| 9. 系统内 / 端到端 | 执行 / 不适用 | systest/aindops pass（30 例，17s）；e2e 计划表态 `not_needed`（无部署面改动） |
| 10. 证据 | 执行 | `latest/{unit/aindops,unit/cli,systest/aindops}` + `latest/checks/shell-syntax.json` + `runs/` 回传；静态 `shell-syntax` rc=0 |
| 11. 提交并推送 | 执行 | 验证产物、C 实例表、报告随分支提交并推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 unit 首轮 | 容器 Linux 下 `norm-path-existence` 把 `skills/...` / `deploy/...` 省略号占位当真实路径 → unit/aindops fail（1/936） | 守卫缺陷（Windows 路径规范化掩盖）；修复为「含 `..` 的 token 跳过」并补单测，重跑 pass；失败轮指纹 `3371e717` 与通过轮 `3bfec0a5` 留痕 |
| 步骤 9 e2e | 未执行（计划表态 `not_needed`） | `verify-standards` §七「显式豁免的层不产生证据义务」；理由见 `test-plan.md` 分层表态段 |
| 步骤 8 build | 零镜像产出 | 零工作负载项目（空镜像清单），判据 `deploy/project.yaml` |
| 步骤 10 回传验收③ | 目标机工作树非空（21 件 `latest/`、`runs/` 证据未跟踪；证据正式载体 = 本仓入库副本） | `verify-standards` §7.1：① 集合相等（5 轮，两侧同名）与 ② 逐件 blob 相等（14 件 sha256 全等）已验；③ 记「回传失败（工作树洁净度）」，按 §八「记账 + 继续」不阻断 |

## 三件套语义对齐结论

| 迭代 | 链覆盖 | 结论 | 理由 |
|------|--------|------|------|
| 2026.12.09-checker-consistency | R-1..R-6 → D1..D10 → unit/systest 通过标准全覆盖 | 对齐 | 每条 R 均有判据摘要，且由 D 决策或 tasks 验证项落到具体命令；e2e 显式 `not_needed` 无证据缺口 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.09-checker-consistency | mixed（norm + code） | `aind-norm-audit` | pass（0 不合规；2 note 合规迁移记录；11 advisory 存量） | `test-reports/norm-audit.md` |
| 2026.12.09-checker-consistency | mixed（code 面） | 不适用（无 audit 面） | 不适用 | 机器判定口径 `gate-rubric.md` §三 `code` 面 |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| F-106 | F | 计数示例 / 导语 / 计数断言三项已实测修完，行状态仍「待修」 | 交 master 侧 `aind-workitem-close` 关闭 |
| 既有承接 4 行 | D/F | 派发时按条目逐个写拟立名，与本迭代 4 个 change 名不一致 | 交 master 侧以 `update` 事件对齐承接 `change` 名 |
| 新发现-1 | F | `check_skill_contracts` 存量 2 处旧名命中（`roadmap→charter`，master 基线同红） | 暂缓（`check_skill_contracts` 下一轮规范面修订时顺手修） |
| 新发现-2 | F | 模板 `qualify-report.md` 内容面审计表存在重复表头行 | 暂缓（`templates/` 下一轮体例修订时顺手修） |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 29 / 26 | — | — | 无 |
| systest | 17 | — | — | 无 |
| static | — | — | — | — |
| e2e | — | — | — | 不适用（not_needed） |

## 三件套内容指纹

| 文件 | sha256 |
|------|--------|
| requirements.md | `5a0d81e495d64baccca9d91884ca724419f7242566284471f8b7f1561c47d214` |
| design.md | `46aa8e61aba9a3c4ce250574aef7bc73793afcc96f4fb432bef151a2e851a887` |
| test-plan.md | `f3c86f6efa5838417240f198cd00bcf6e47d89f84e99c604a46fbe250432468f` |
