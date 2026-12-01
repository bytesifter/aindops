# Tasks

## 1. 基线

- [x] 1.1 记录引用面基线：43 文件 / 87 处、带锚 20 处，按层分布留档。验证：`grep -r AGENTS-openspec`（排除 archive / `dev-notes`）计数与 proposal 一致。

## 2. 规范正文

- [x] 2.1 `git mv norms/flow/AGENTS-openspec.md norms/flow/AGENTS-workbench.md`，H1 改「变更工作台规范」，归属行保持流程层。验证：新文件存在；`ls norms/flow` 无旧名。
- [x] 2.2 §一：删引擎命令枚举（new / propose / apply / archive），自指闭环并入边界段。验证：§一 无四命令枚举，仍含「自指」一句。
- [x] 2.3 §二：删「三类任务自动归类」与指向不存在的钩子行（原 L28–L30）。验证：`grep "三类任务各至少一项"` 全仓 0 命中；§二 保留 TDD 配对 / 内容边界 / 闭环触发 / 测试下限。
- [x] 2.4 §三：删 `validate` 注，首段补「阶段清单随工具版本演进，本节只附着团队检查」。验证：§三 无 `validate` 注；含「随工具版本演进」。
- [x] 2.5 §四：删 YAML 模板、`<project_context>` 注入叙述、`project.md` 迁移段，只留 context 要求 + 工具文档指针 + 一句 apply guidance 建议。验证：文件无 `operations:` 块、无 `project_context`、无 `project.md`；§四 行数 ≤ 8。
- [x] 2.6 页脚：`最后更新` 2026-12-01、`版本` 2.21 → 2.22。验证：`python skills/_shared/tests/check_norms.py .` rc=0。

## 3. 指针清扫

- [x] 3.1 `norms/` 9 件路径替换（含本文件 §三 钩子表「依据」列的自引用）。验证：旧名在 `norms/` 活跃面 0 命中。
- [x] 3.2 根 `AGENTS.md` §二 路由行：改名 + 触发条件改「变更工作台作业（propose / apply / 准出 / 准入 / 归档 / worktree 操作）」。验证：路由行指向新路径且触发条件含该括注。
- [x] 3.3 `skills/` 11 件路径替换。验证：旧名在 `skills/` 活跃面 0 命中。
- [x] 3.4 `.dsh/skills` 镜像同步（12 件）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。
- [x] 3.5 `docs/reference/norm-map.md`、`docs/reference/skill-map.md` 条目更新。验证：两文件指向新路径，旧名 0 命中。
- [x] 3.6 `cli/src/opencode.ts` 注释改名 + 重建 `cli/dist`。验证：`cli/dist/opencode.js` 与 src 同注释、旧名 0 命中（node_modules 缺失时改用仓库既有构建链并留痕）。
- [x] 3.7 `skills/_shared/tests/norm_keywords.yaml`：`source` 改名；「钩子表」锚 `§四` → `§三`。验证：该行 anchor 为 `§三`。
- [x] 3.8 `articles/skill-invocation-discipline.md` 1 处路径更新。验证：旧名 0 命中。

## 4. 校验与留痕

- [x] 4.1 跑 `check_norms.py .` / `check_norm_map.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_docs.py .` / `check_bom_free.py .`。验证：全部 rc=0。
- [x] 4.2 活跃面旧名终扫：`grep -r AGENTS-openspec` 排除 `openspec/changes/archive/**` 与 `dev-notes/**`。验证：0 命中。
- [x] 4.3 历史面清单：archive 与 `dev-notes` 的命中数留档并注明「不回写」。验证：清单与处置写入执行记录。
- [x] 4.4 文档影响分析：除 `docs/reference/norm-map.md` / `skill-map.md` 外，核对 `docs/` 是否有其他承接点。验证：结论与理由写入执行记录（无承接需给理由）。
