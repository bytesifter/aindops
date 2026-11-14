# 规范体系审计（W7 内容面 norm）

- 规范体系根：`D:\code\andops\.agents\worktrees\define-skill-classification`
- 分支：feature/define-skill-classification
- 时间：2026-11-15 00:07
- 审计对象：本轮改动的 `norms/AGENTS-skill.md`、`skills/_shared/references/mode-schema.md`，以及 `docs/technical/mode-system.md` / `docs/reference/mode-matrix.md`
- 依据：根 `AGENTS.md` §六；`skills/and-norm-audit/references/audit-standards.md`

## 一句结论

**通过（0 确证问题 / 1 待人工确认 / 0 未验证）**

## 八维度判定板

| 维度 | 判定 | 理由 |
|---|---|---|
| ① 归属与加载 | 通过 | `AGENTS-skill` 仍在触发层；根 `AGENTS.md` 路由未改；`mode-schema` 仍是 skill 契约 |
| ② 交叉引用 | 通过 | `check_norms.py` errors 0；死引用 `ops-skills-manual` 已改 `maintainer.md`；`mode-matrix` / `mode-schema` 目标存在 |
| ③ 边界与重复 | 待确认 | `AGENTS-skill` §七 与 `mode-schema` §二 都写 flow / capability 定义；前者是作者规范摘要、后者是契约权威，是否为可接受摘要需人判 |
| ④ 内部一致性 | 通过 | 章号一..七连续；skill 级类型表已删；描述规则与 checker 一致 |
| ⑤ 可执行性 / 正确性 | 通过 | `check_skill_contracts` 0 命中；4 个负样例覆盖 line / path / contracts / 标签 |
| ⑥ 元数据 | 通过 | `AGENTS-skill` 3.0 / 2026-11-14；`mode-schema` 2.1 / 2026-11-14；无重复元数据 |
| ⑦ 语言政策 | 通过 | `check_norms` 0；无 SHALL/MUST；模态标记统一 |
| ⑧ 时效性 | 通过 | docs 2.1；checker 规则与 2.x 字段一致；无过时命令 |

## 确证问题

无。

## 待人工确认

| 维度 | 文件:行 | 事实 | 依据 | 证据强度 |
|---|---|---|---|---|
| ③ 边界与重复 | `norms/AGENTS-skill.md` §七 / `skills/_shared/references/mode-schema.md` §二 | flow / capability 定义在两处出现 | 根 `AGENTS.md` §六.7 主题单一权威；§六.10 引用化 | 语义·存疑 |

> 建议：若要求严格单源，可把 `AGENTS-skill` §七 收缩为「定义见 mode-schema」+ 作者落点；本 W7 保留摘要以便作者不跳文件。非阻断。

## 信息·通用项

- `AGENTS-skill` 已不再维护 14/16/17 计数，改为 `mode-matrix` 指针；计数漂移风险下降。
- `mode-schema` 契约族补 `readiness`，与 `and-env-ready` 现有 mode 表一致。
- 本审计只读；未改任何规范文件。
