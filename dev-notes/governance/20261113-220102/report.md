# 集成收口报告 20261113-220102

- 时间：2026-11-13 22:01:02
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md（随合并入树的版本，含本分支交付的 §九「一轮一目录」契约）

## 要点（先看这里）

- 本轮合并：1 个分支（fix-integration-evidence-integrity）；未合并：0 个
- 归档：1 个 change（2026-11-13-fix-integration-evidence-integrity）；收口提交 / 发布：已提交（T1）/ T2 待推送
- 需要你处理 / 异常：目标机 feature worktree 移除被拒（untracked 证据，F-38 复发路径）——交 and-feature-discard 兜底，不阻断

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/fix-integration-evidence-integrity | 2026.11.13-fix-integration-evidence-integrity | fix-integration-evidence-integrity | unit=needed / systest=needed / e2e=needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons 空） | 已合并(--no-ff, 92455a00，形态 ok) | 成功 |

- 门禁判定取 feature worktree 口径（F-31 既有回避注记：master `--ref` 评估的证据解析缺陷待修）；判定输出 `allowed=true`、per_layer 全 pass、per_check pass、指纹 dc0536f6。
- `worktree_merge_form.py`：already_merged / merge_sha=92455a00 / reasons 空（形态 ok）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-fix-integration-evidence-integrity | 全覆盖 | 对齐 | R-1 → D1 → unit 指纹三态断言；R-2 → D2/D3 → systest 契约 (14) 组 + §九义务；R-3 → 排除面单一权威断言；准入时刻复判（防准出后删文档窗口）——复判值同准出（docs_triad 全 ok） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-integration-evidence-integrity | 过(unit/systest/e2e 全 needed) | 已归档（archive/2026-11-13-fix-integration-evidence-integrity） | 已合并进主 spec | 是（T1 结构提交） |

- 本仓 skip_specs（AGENTS.md §六.9）：无 spec delta，归档仅移动 change 目录。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: fix-integration-evidence-integrity master 收口` | 成功 / 失败(原因) | T1 结构提交：归档产物随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261113-220102` | 成功 / 失败(原因) | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 目标机 master worktree ff 至 ce82e52；ns andops-master 建立成功 |
| unit | 已执行 | unit/andops pass + unit/cli pass（指纹 0abf3271，落点 20261113-220848 / 20261113-221112——**落点分裂，见异常 2**） |
| integration（系统内） | 未执行(证据未收) | systest Job 已执行，Job 与一次性域随 e2e 演练末步 `recycle --branch master` 连 ns 清理（编排偏差：e2e 先于 systest 收证），证据不可收——交新轮 T2 重跑 |
| e2e | 已执行 | 全动词演练 rc=0；e2e 层证据 pass（指纹 0abf3271，落点 20261113-221515） |

> T2 追加注记（2026-11-13 22:20）：三层中两层 pass（unit ×2 / e2e）；systest 执行未收证（编排偏差）。**「一轮 T2 一个档案袋目录」契约缺陷确证**：`verb_test` 的裸 `local EV_ROOT EV_LATEST`（deploy.sh:1059）清空继承的环境值（bash 5.3 local-shadow 实证：裸声明现造 / 显式 `${EV_ROOT:-}` 继承钉住），`evidence_root` 的环境值优先层在 verb_test 链路不可达——契约 (14) 组直测 `evidence_root` 未覆盖该层（TDD 盲区）。修复走新 change `fix-ev-root-clobber-in-verb-test`，其 admit 轮 T2 实证钉目录。

## 未合并（原因）

（无——本轮无未合并对象）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-fix-integration-evidence-integrity | mixed | and-norm-audit（norm 面；code 面无路由以 pytest/契约确定性覆盖，F-14 既有缺口记账） | 八维度聚焦全通过，0 确证问题 | 迭代 `test-reports/norm-audit.md` |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止） | 目标机 feature worktree `git worktree remove` 被拒（contains modified or untracked files——目标机证据为未跟踪态，F-38 复发路径；[禁止] --force）→ 交 and-feature-discard 兜底（乙档），不阻断收口 |
| 集成验证（追加） | T2 证据落点分裂：「一轮一目录」契约被 `verb_test` 裸 `local EV_ROOT EV_LATEST` 清空环境值击穿（bash 5.3 local-shadow；最小复现 DIRECT_GLOBAL 钉住 / VIA_LOCAL_BARE 现造 / VIA_LOCAL_INHERIT 钉住）——修复 change `fix-ev-root-clobber-in-verb-test`（T2 本轮 unit/e2e 证据内容有效、指纹 0abf3271；systest 未收证；上轮 admit 的孤儿证据 26+1 件经 sha 对账移入 /root/.andops/tmp/andops/governance-orphan-20261113/ 备份） |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
