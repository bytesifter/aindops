# 迭代需求：norm-gate-hygiene

- 分支：feature/norm-gate-hygiene
- 批次：2026.11.29

## 需求清单

- R-1 仓库行尾策略声明：新增 `.gitattributes`（`* text=auto eol=lf` + 二进制后缀 `binary`），使文本行尾去由仓库表态，而非由开发机 `core.autocrlf` 决定（change `add-eol-policy` / 台账 F-26）。
- R-2 版本锚形态合法化：两树 56 份 `SKILL.md`（`skills/` 与 `.dsh/skills/`）的 frontmatter `version` 全部复位为 `x.y.z`，畸形 `.0.x.y` 清零（change `normalize-skill-version-anchor` / 台账 F-123）。
- R-3 版本形态机械断言：`check_skill_contracts.py` 对 `version` 校形态（首点 / 两段 / 四段 / 缺字段均报红），并带双向可证伪用例（同上）。
- R-4 引擎取根统一：新增单原语 `repo_root.resolve`，使指纹排除面与声明面根的读取都定位到同一仓库根（change `align-fingerprint-scheme-replica-root` / 台账 F-173）。
- R-5 两面口径一致可验证：源面与 `.dsh/skills` 副本的 `fingerprint_scheme()` 相等（当前基线 `aeba16f6acd1`），且副本不再打印「未读到 `norms/agents-defaults.yaml`」假告警（同上）。
- R-6 迁移记录判据落条：根 `AGENTS.md` §六.6 增「一次性迁移记录」判定与处置——动作方法 [禁止] 收进 norms；约定后果与文件修订记录按原样保留（change `audit-migration-logic-in-norms` / 台账 F-108）。
- R-7 norms 清点与改写：按判据清点 norms 全量并改写命中项，一次性叙述的时点清零，历史迭代目录改为「冻结形态」并保留可判定性（同上）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 F-26 总分 61（D2 频率 4：Windows 工作区每轮受影响） |
| R-2 | P1 | 台账 F-123 总分 54（版本锚不可解析，双根扩散 56 处） |
| R-3 | P1 | 同上（无守卫即复发，R-2 的持续面） |
| R-4 | P1 | 台账 F-173 总分 59（D1 影响 4：准入伪阻断，已实际发生一轮） |
| R-5 | P1 | 同上（口径等式是 R-4 的可验收面） |
| R-6 | P1 | 台账 F-108 总分 64（D1 影响 4：本轮已因此走过一次错误方向的 change） |
| R-7 | P1 | 同上（判据落条后必须落地，否则 norms 仍混一次性记录） |

## 判据摘要

- R-1：`git check-attr text eol -- skills/_shared/data_plane.py` 输出 `text: auto` 与 `eol: lf`；`git check-attr text -- articles/a.png` 输出 `unset`；`git ls-files --eol` 中 `i/crlf` 计数 = 0。
- R-2：两树 56 份 `SKILL.md` 审计 `version` 全部匹配 `^[0-9]+\.[0-9]+\.[0-9]+$`（本迭代实测 56/56）。
- R-3：`python skills/_shared/tests/check_skill_contracts.py` rc=0；五态用例（合法 / 首点 / 两段 / 四段 / 缺字段）全通过。
- R-4：`python -m pytest skills/_shared/tests/test_repo_root.py` 全通过；`worktree_merge_check._defaults_root()` 与 `declaration_root._repo_root()` 均返回仓库根。
- R-5：源面与副本 `fingerprint_scheme()` 相等且等于基线 `aeba16f6acd1`；副本 `_repo_root()` = 仓根且 stderr 无「未读到」告警。
- R-6：根 `AGENTS.md` §六.6 命中「一次性迁移记录」判据文本；`python skills/_shared/tests/check_norms.py .` rc=0。
- R-7：三处已改写文件（`AGENTS-docs.md` / `agents-defaults.yaml` / `AGENTS-test.md`）的 `2026-11-08` 与 `2026-11-13` 命中数 = 0；类型要素（身份锚 / `legacy/` / `test-reports/` / 空迭代不回填）逐项仍在。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `and update` 的下游项目 | 无需改动：行尾策略不在分发面（`.gitattributes` 不随 `and init` / `and update` 下发）；norms 文本与 skill 版本形态属声明面更新，无契约变更 | 否 | 无 |

**最后更新**：2026-11-29
**版本**：0.1
