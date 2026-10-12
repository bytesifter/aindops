# 单元测试报告 add-andops-roadmap-and-architecture-overview

- 时间：2026-10-11 22:36:24
- 应用：338194
- 分支：feature/add-andops-roadmap-and-architecture-overview
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：43
- 通过：43
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 43 passed in 0.63s |
| `python skills/_shared/tests/check_norms.py . --format text` | pass | errors 0 / warnings 0（本变更触及规范正文 `norms/AGENTS-glossary.md`） |
| `python skills/_shared/tests/check_skill_copy_sync.py` | pass | 副本同步 0 处不一致（本变更未改 skill 副本，回归） |
| `python skills/_shared/tests/check_declaration_keys.py` | pass | 声明面键 0 处缺失 |
| `python skills/_shared/tests/check_base_definition.py` | pass | 基础定义不变量 0 处违规 |
| `python skills/_shared/tests/check_no_action_verbs.py` | pass | 共享契约动作动词 0 处命中 |
| `python skills/_shared/tests/check_no_loose_defaults.py` | pass | 默认常量散落 0 处命中（扫 33 文件） |
| `openspec validate add-andops-roadmap-and-architecture-overview --strict` | pass | 退出码 0；`skip_specs` 生效（零 delta 合规） |

## 关键风险

- 本变更为**纯文档变更**：新增 `docs/roadmap.md` 与 `docs/architecture/README.md`、退役 `docs/process-vision.md`、活跃引用改指 `docs/roadmap.md`（`norms/AGENTS-glossary.md` / `docs/ops-skills-manual.md` / `README.md` / `openspec/config.yaml`）。无代码、无运行时行为 → 无单元断言对象，证据以 `_shared` 回归套件 + 规范一致性检查器 + openspec 结构校验为主；覆盖率未测量。
- 文档正文合规（无 `---` 分隔线、标题不跳级、代码块标语言、单一权威「摘要 + 指针」）为 **AI 语义判定 + 人工确认**，非机器断言。
- **历史快照仍引用旧路径**：`openspec/changes/archive/**`、`dev-notes/analysis/iteration-efficiency/README.md`、`dev-notes/requirements/**`、`dev-notes/governance/**` 仍含 `process-vision` 字样——属时间点快照，按设计 D7 **不回改**；活跃引用（`norms/` `docs/` `README.md` `config.yaml`）已改指并复核为 0。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`（会话入口为**游离态 detached HEAD**，非 master → 放行；固化时落 `feature/add-andops-roadmap-and-architecture-overview`）。
- 变更完整性前置门禁：`worktree_merge_check.py --change add-andops-roadmap-and-architecture-overview --completeness-only` → `total 15 / done 15 / incomplete 0` → **全部 complete** → 放行，无需人判。
- 分支携带 changes：`worktree_branch_changes.py --base master` → `add-andops-roadmap-and-architecture-overview`（complete）→ 单 change。
- 合并门禁档位：`worktree_merge_check.py --change ...` → **`tier=2`**（`per_layer`: unit 必需）。
- 档位（profile）取默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑；环境层按项目声明 `env: skip` 跳过）。
