# Tasks

> 权威落点：契约改动落 `norms/core/`（`skills/_shared/references/` 为 `sync_core_snapshot.py` 生成的快照，[禁止] 手改）；文档计数以 `docs/reference/mode-matrix.md` 为唯一投影。

## 1. 契约：`abandon` 动作与放弃边

- [x] 1.1 `norms/core/lifecycle-object-contract.md` §三 导语的 phase 闭集加 `abandon`（5→6），B 表增 `abandon` 行（`consumes=active-change / local-worktree / feature-branch / session`、`produces=deleted / reclaimed / archived`、`executor=aind-feature-abandon`、`requires=validate-identity + audit（清单）`、`requirement=required`、`skip_policy=无在途对象 → not_applicable；未授权 → blocked-human`、`evidence=废弃报告 + 丢件清单 + 授权记录`、`failure=删除即停`）；验证：B 表动作行 = 27（F-70 完成后 26 + 本 change 1）且 `check_lifecycle_object_list.py .` 仅剩存量 1 条基线红。
- [x] 1.2 §五 阶段 owner 增 `abandon` 行（owner = master（`aind-feature-abandon`），动作 `abandon / report`，边界 = 只碰未合并且在途对象、[禁止] 碰已合并 / `durable` / `released`、台账关闭不越权）。
- [x] 1.3 A 表 `active-change` / `local-worktree` / `feature-branch` 三行的 `close_disposition` 补 `abandon（经授权）`；会话行不动。
- [x] 1.4 §六 增不变量 9：`abandon` 只作用于未合并且在途对象；已合并载体仍归 admit 主回收 / discard 乙丙档。契约页脚升版 + 「变更记录」追加（change `add-iteration-abandon-skill` / D-22）。

## 2. 新 skill：`aind-feature-abandon`

- [x] 2.1 `skills/aind-feature-abandon/SKILL.md`：frontmatter（`name` / `version: 0.1.0` / `description` 含触发与反触发 / `metadata.requires`）+ 单行 mode 声明（`abandon` / 流程 / 实现环 / `apply` 路径 / 终态「在途迭代已废弃」/ 门「确认 + 丢件清单」/ 契约 `lifecycle-object-contract`）+ 执行入口（master worktree）+ 入参（`objects` 点名 / `dry_run`）+ 安全红线（逐对象授权 / [禁止] 批量 / [禁止] 碰已合并 / 不写台账）+ 义务（丢件清单、复验实时状态、报告）+ 停止纪律 + 标准驱动（指针 `references/abandon-standards.md`）+ 反触发 + 协作边界。
- [x] 2.2 `skills/aind-feature-abandon/references/abandon-standards.md`：对象清单（change / worktree / branch / session + 终态与顺序）、授权形态（逐对象 + `dry_run`）、丢件清单（未入库内容 / blob 不可达判定）、与 discard / admit 的计算边界、报告要求与交付面、「承接行处置单」形态。
- [x] 2.3 验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0（frontmatter / mode / 章结构 / 引擎绑定零命中）。

## 3. 文档计数与反触发

- [x] 3.1 `docs/reference/skill-map.md`：§2.2 实现环图补「3 开发 → 放弃（abandon）」路径说明、§3 实现环增行（`实现 | change / 迭代 / 分支 / 会话 | 撤销承接（废弃） | aind-feature-abandon`）、§3 标题与计数行 28→29、§5 计数文本同步。
- [x] 3.2 `docs/reference/mode-matrix.md`：头行「28 个」→ 29、矩阵增 `aind-feature-abandon | abandon | 流程 | 实现 | 交付 | 已废弃 / 确认+丢件清单`。
- [x] 3.3 `skills/aind-feature-qualify/SKILL.md` / `skills/aind-feature-admit/SKILL.md` / `skills/aind-feature-discard/SKILL.md` 的反触发段补「在途迭代主动放弃 → `aind-feature-abandon`」；验证：`check_skill_contracts.py` rc=0、`check_norms.py .` errors=0（skill-count-consistency 对拍通过）。

## 4. 副本与 manifest

- [x] 4.1 `python skills/_shared/local_copy_sync.py` 镜像 `.dsh/skills/`；验证：`check_skill_copy_sync.py .` 0 处不一致、`check_core_snapshot.py` rc=0。
- [x] 4.2 宿主 `.aindops-manifest.json` 的 skills 列表由 master 侧 `aind update` 刷新（本树不执行）；报告记「manifest 待刷新」并保留该 follow-up。

## 5. 全量守卫

- [x] 5.1 依次跑 `check_lifecycle_object_list` / `check_host_boundary_rows` / `check_skill_contracts` / `check_report_schema --type governance` / `check_skill_copy_sync` / `check_core_snapshot` / `check_norms`，口径 = 0 新增红（存量 1 条 `recycle` + 8 条 F-177 不计）；输出贴入准出证据。
- [x] 5.2 新 skill 自检：`openspec validate add-iteration-abandon-skill`、mode 行与 `mode-matrix` 行逐字段一致、`skill-map` 目标态计数 = 目录数。

## Workflow follow-up

- 宿主 `.aindops-manifest.json` 的 skills 列表待 master 侧 `aind update` 刷新（本树只做 `.dsh/skills` 镜像；本 change 已记该 follow-up）。
- 与同批 `add-stash-lifecycle-object`（F-70）串行：两者同改 `lifecycle-object-contract.md`（A / B / C），先 F-70（对象）后本 change（动作 + skill）。
- **与 C 批 `D-39`（`add-worktree-switch-skill`）的计数冲突**：两 change 各自把 skill 计数 28→29；两批合并后真实计数 = 30（两个新 skill），合并时 [必须] 复核 `mode-matrix` 行数 / 目录数 / `skill-map` 计数并对齐（不可保留任一侧的 29）。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 D-22；台账实际关闭走 `aind-workitem-close`（本 skill 只出「承接行处置单」）。
