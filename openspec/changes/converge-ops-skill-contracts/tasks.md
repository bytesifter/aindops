# Tasks

> 本 change 的交付物：三件套（`and-verify` / `and-integrate` / `and-local-governance`）与共享引擎 `_shared/` 的契约收敛（集群操作契约 / 步骤三态 / change 完整性门禁 / master 状态边界 / 保留阈值），外加 `and-release` 占位桩。proposal / design 是过程契约，不是交付物本身。
> 实现走后续 `/opsx-apply`；本 change 为 skill 行为标准变更（`skip_specs: true`），不改 `cli/`、不改项目 `deploy/`。

## 1. 集群操作契约单一权威（design D1）

- [x] 1.1 新增 `skills/_shared/references/deploy-contract.md`：写明两档规则——运维变更动作（集群部署 / 应用部署 / 应用升级）`[必须]` 经项目部署入口、`[禁止]` skill 直接变更集群；测试验证类访问可直接访问。验证：文件存在且含 `[必须]`/`[禁止]` 两档；grep 确认未点名具体项目实现（无 `deploy.sh` 字样）
- [x] 1.2 三个 skill 的 references 改为指针引用该契约、删各自复述：`verify-standards.md §五`、`integration-standards.md §九`、`governance-standards.md §清理`。验证：三处均指向契约文件，且三处不再重复「seed 由 skill 给 / 前缀由入口合成」正文

## 2. 验证步骤三态（design D2）

- [x] 2.1 改 `skills/and-verify/references/verify-standards.md §三/§七`：步骤结局补第三态「不适用（报告记『未执行』，继续）」；仅「目标依赖该步骤且做不成」为「阻塞（停）」。验证：§七 含三态且不再把「部署入口缺失 / 部署失败」一律记为停
- [x] 2.2 改 `skills/and-verify/SKILL.md` 的 Step4 / Step5 / 停止纪律，与 §三/§七 三态一致。验证：SKILL 含「不适用 → 记未执行 → 继续」措辞，且无「部署失败即停」旧口径残留
- [x] 2.3 对齐「未执行」标记格式：verify 报告口径与合并门禁解析口径一致（`worktree_merge_check.py` 的 `NOT_EXECUTED_MARKERS`）。验证：verify-standards 报告口径显式列出「未执行」标记，grep 与脚本标记集合一致

## 3. change 完整性门禁（design D3）

- [x] 3.1 改 `skills/_shared/worktree_inventory.py`：`change_to_branch` 关联由「命名匹配」扩为「命名匹配 ∪ 分支相对 master 的 diff 命中 `openspec/changes/<name>/`（排除 `archive/`）」。验证：补/改 `skills/_shared/tests/` 单测「多 change 分支返回 {C1, C2}」通过
- [x] 3.2 改 `skills/_shared/worktree_classify.py`：`change_by_branch` 单值 → 列表；分支携带集合中任一 change 为 `in-progress` 即不可 `pending_merge`（保持分支保留）。验证：补/改单测「携带 {complete, in-progress} → 不 pending_merge」通过
- [x] 3.3 改 `skills/_shared/worktree_merge_check.py`：新增 change 完整性判定（复用 `tasks.md` 读取），确定性输出 `tasks_total / tasks_done / incomplete`，并作为门禁判据（补 §三档位 1「任务勾选」实现）。验证：补/改单测「含未勾任务 → 阻断」「全勾 → 通过」均通过
- [x] 3.4 改 `skills/and-verify/SKILL.md` + `verify-standards.md`：加前置门禁——「分支携带的 changes 全 complete」否则停下报告。验证：SKILL 含前置门禁步骤（未完成即停），且判定引用 `_shared` 输出
- [x] 3.5 改 `skills/and-integrate/SKILL.md Step1` + `references/report-template.md`：对 `in-progress` 未合并分支记「未合并（原因）：change 未完成」，不再静默。验证：report-template「未合并（原因）」含「change 未完成」类原因
- [x] 3.6 同步 `skills/and-integrate/references/integration-standards.md §三`：档位 1 判据与 `worktree_merge_check.py` 实现一致（去掉「声明了但未实现」的漂移）。验证：grep §三 与脚本表述一致，脚本确有对应判定
- [x] 3.7 同步共享契约：`skills/_shared/references/inventory-contract.md`、`classify-contract.md`（新字段 / 判据 + 版本记录）。验证：两契约含新关联模型与多 change 门控表述，且与代码一致

## 4. and-release 占位桩（design D4）

- [x] 4.1 新增 `skills/and-release/SKILL.md`：`description` 标注「占位 · 未实现」；正文声明「被调用即停下报告『尚未实现』，不执行任何动作」；含未来职责草案（master 发布：版本 / tag）与边界（不集成 / 不验证 / 不看管）。验证：文件存在；`description` 与正文均含「未实现 / 占位」且含「调用即停」

## 5. master 状态边界（design D5）

- [x] 5.1 改 `skills/and-integrate/SKILL.md Step4`：收口提交范围限定**本次运行产物**（merge 提交 + 归档产物 + 集成报告）；进入时若 master 已脏（非本次产物）→ 停下报告，不擅自纳入。验证：Step4 无裸 `git add -A` 全工作区扫描，且含「进入脏则停」表述
- [x] 5.2 改 `skills/and-integrate/references/integration-standards.md §六`：提交由「本次产物」决定、发布由「领先」决定；不碰 master 历史滞留。验证：§六 含「本次产物」口径，无「脏即 add -A 全收」表述
- [x] 5.3 改 `skills/and-integrate/references/report-template.md`：收口判定口径同步。验证：grep 该文件无「历史滞留收口 / add -A 全收」旧口径残留

## 6. 保留阈值集中可配（design D6）

- [x] 6.1 在 `norms/agents-defaults.yaml` 新增 `session_idle_days: 2`（会话闲置阈值）。验证：文件含该键且值为 2
- [x] 6.2 改 `skills/and-local-governance/SKILL.md` + `references/governance-standards.md` + `_shared/references/{gate,classify}-contract.md`：改为读取 `agents-defaults.yaml` 的 `session_idle_days`（`--idle-days` 仍可覆盖）。验证：grep 无硬编码「15」残留（历史版本记录除外）
- [x] 6.3 改 `_shared/worktree_gate.py` / `worktree_classify.py` 的参数兜底默认 15 → 2。验证：两模块 `--idle-days` 缺省兜底为 2（grep `default=`），既有单测仍通过（必要时更新断言）

## 7. 生成物与收口验证（仅集成检查）

- [x] 7.1 执行 `and update --repo <本仓 worktree>` 重生 `.opencode/`；确认新增 `and-release` 派生（command + skill）。验证：源与生成物对应文件 MD5 逐一致，`.opencode/commands/and-release.md` 与 `.opencode/skills/and-release/` 存在
- [x] 7.2 全仓复核：`python -m pytest skills/_shared/tests/` 全绿；grep 无复述残留 / 旧口径（`add -A` 全收、in-progress 静默跳过、§三档位1「声明未实现」）；`openspec validate converge-ops-skill-contracts` 通过。验证：上述命令输出与 grep 结果
