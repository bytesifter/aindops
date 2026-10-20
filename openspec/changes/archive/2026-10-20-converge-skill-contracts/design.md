# Design

## Context

见 `proposal.md - Why`。补充已核对的事实：

- 6 份待改 spec 的 requirement 数：design-system 6、implementation 7、openspec-upstream 3、norm 9、article 9、env-ready 6，合计 40 条。
- 指针式目标形状已存在于 `and-env-tidy` / `and-feature-discard` / `and-feature-admit` / `and-feature-qualify` / `and-machine-manage`：Purpose 声明采用，正文只保留「行为标准权威指针」及职责边界。
- OpenSpec 的 delta 不承载已有 capability 的 Purpose；`openspec instructions specs` 明确要求「改已有 capability 的 Purpose 直接编辑主 spec」。
- `and-openspec-upstream-audit` 的矛盾文本位于主 spec 的 Purpose（「三层上游（愿景/架构/技术方案）」）与 Scenario 标题（「三层引用完整」）；Requirement 正文本身已写「运行时抽取」。
- 现有守卫：`check_norms.py`（规范一致性）、`check_skill_residue.py`（空壳 / 悬空 spec）、`check_skill_copy_sync.py`（副本一致）；均不查旧名与指针式。

## Goals / Non-Goals

**Goals:**

- 6 份 skill spec 回到 `norms/AGENTS-openspec.md` §一 规定的「采用声明与指针」形态。
- 活跃面旧名清零，并留下可机检的旧名台账。
- 新增一个守卫，使「旧名 / 指针式 / 五面一致性」从人工检查变为可执行检查。

**Non-Goals:**

- 不改变 6 个 skill 的执行入口、门禁、义务、停止纪律。
- 不新增 audit 能力，不做 audit 三件套的测试补齐（下一个 change）。
- 不改 `andops-cli` 的退役 skill 示例、`machine-standards.md` 与 `check_skill_self_ref.py` 的历史教训（进入允许清单）。
- 不处理下游项目引用（myagent / mynewapi）。
- 不碰 installs registry、buildkit、version-release。

## Decisions

**D1：requirement 用 delta 删除，Purpose 直接改主 spec**

6 份 delta 各含 `## REMOVED Requirements`（逐条带 Reason + Migration）与 `## ADDED Requirements`（1 条指针 requirement）。Purpose 不在 delta 中，按 OpenSpec 指令直接编辑 `openspec/specs/<capability>/spec.md`。

理由：delta 是 OpenSpec 对「requirement 变更」的唯一可校验通道；Purpose 在已有 capability 上不由 delta 承载。已否决「整份 spec 用 `skip_specs` 直接重写」——虽然行为不变，但 requirement 集合确实变了（40 条移除、1 条新增），用 `skip_specs` 会跳过 delta 校验与归档留痕。

**D2：指针 requirement 统一为「1 条 requirement + 2 个场景」**

每条 ADDED requirement 只声明：采用哪个 skill、行为标准权威是哪个 `references/` 文件、本 spec 不复述正文。场景固定为「spec 作为采用声明」与「行为标准变更不同步 spec」。具体职责边界（如 `and-env-ready` 的五面、`and-norm-audit` 的八维度）不再写进 spec，由 `references/` 承载。

理由：形状可机检（guard 只需查 requirement 名与关键词），也避免各 spec 继续长出不同的复述风格。已否决「保留职责边界 requirement」——它会重新引入行为正文，且 6 份 spec 的边界粒度不一致。

**D3：`norms/retired-names.yaml` 是旧名的单一台账**

结构：

```yaml
retired:
  - old: audit-openspec
    new: and-openspec-upstream-audit
    since: 2026-10-17
  - old: and-machine
    new: and-machine-manage
    since: 2026-10-17
  # ...
allow:
  - path: openspec/specs/andops-cli/spec.md
    reason: 退役 skill 的清理示例
  - path: skills/and-machine-manage/references/machine-standards.md
    reason: 改名教训
  - path: skills/_shared/tests/check_skill_self_ref.py
    reason: 改名教训
```

理由：旧名清单不写死在脚本里，改一次台账即可覆盖下一轮改名；允许清单显式记录「为什么这处旧名要保留」，避免用宽泛正则掩盖债务。

**D4：新增 `check_skill_contracts.py`，不扩 `check_norms.py`**

检查三项：

1. **五面一致性**：`skills/<s>/` = `SKILL.md` 的 `name` = `openspec/specs/<s>/` = `.opencode/commands/<s>.md` = `.opencode/skills/<s>/`（对 `and-*` skill）。
2. **旧名扫描**：扫 `AGENTS.md` / `README.md` / `norms/` / `docs/` / `skills/` / `openspec/specs/` / `cli/README.md`，命中 `retired` 且不在 `allow` → 报错。
3. **指针式检查**：每份 `openspec/specs/and-*/spec.md` 含 `### Requirement: 行为标准权威指针` 且正文含「不复述行为规则正文」；Purpose 含「行为标准唯一权威」或「采用声明与指针」。

显式跳过 `and-version-release`（占位、无 spec）与 `_shared`（非 skill）；跳过必须有代码内白名单与理由，[禁止] 用通配豁免掩盖真 skill。

理由：`check_norms.py` 的职责是规范体系自身的一致性，混入 skill 契约检查会让它同时承担两类规则；独立脚本更容易单测与单独运行。新增脚本需在根 `AGENTS.md` §六 的「检查器唯一声明处」登记，以维持单一权威。

**D5：旧名清零按「台账 → 机械替换 → 允许清单复核」三步走**

- 先落台账与每处旧名的现行名映射。
- 再按文件类型处理：`SKILL.md` / references / spec 用文本替换；`engine.py` / `test_cache.py` 只改 docstring 与 fixture 字符串，不改缓存语义；`AGENTS.md` / norms / docs 用文本替换。
- 最后逐条复核允许清单，确认每条都有 `reason`，不把真债塞进允许清单。

**D6：`.opencode` 副本由 `and update` 刷新**

`AGENTS.md` 与 `skills/` 改动后，`.opencode/skills/**` 与 `.opencode/commands/**` 由 `and update` 重新生成；`.opencode/.andops-manifest.json` 的 `agentsMdSha256` 随根 `AGENTS.md` 更新。`check_skill_copy_sync.py` 必须为绿。

## Requirement → references 映射

| capability | requirements | references 权威 |
|---|---:|---|
| `and-design-system-audit` | 6 | `skills/and-design-system-audit/references/audit-criteria.md` |
| `and-implementation-audit` | 7 | `skills/and-implementation-audit/references/audit-criteria.md` |
| `and-openspec-upstream-audit` | 3 | `skills/and-openspec-upstream-audit/references/audit-criteria.md` + `lint.py` |
| `and-norm-audit` | 9 | `skills/and-norm-audit/references/audit-dimensions.md` + `skills/_shared/tests/check_norms.py` |
| `and-article-validate` | 9 | `skills/and-article-validate/references/red-lines.md` + `sources.yaml` + `engine.py` |
| `and-env-ready` | 6 | `skills/and-env-ready/references/readiness-standards.md` |
| **合计** | **40** | |

## Risks / Trade-offs

- **[风险] 40 条 REMOVED 的 requirement 名与主 spec 不完全一致 → 归档失败。** → 缓解：delta 已通过 `openspec validate --strict`；实现阶段再跑一次，归档前以主 spec 的 `### Requirement:` 名为准逐条复核。
- **[风险] 主 spec Purpose 直改造成 change 与主 spec 短暂不同步。** → 缓解：Purpose 编辑与 delta 放在同一提交；归档后以主 spec 为准复检 6 份 spec 的 Purpose 与 requirements 一致。
- **[取舍] `and-env-ready` 的「本能力取代 `and-doctor`」被删除。** → 旧名不再出现在活面；溯源信息改由 git 历史承载。若未来需要，可在 `references/` 里以「前身」表述保留，但不进 spec。
- **[风险] 允许清单被滥用，掩盖真债。** → 缓解：guard 要求每条 allow 有 `reason`；评审时逐条确认；允许清单只收「历史教训」与「退役 skill 示例」两类。
- **[风险] 在飞分支 `feature/extract-verification-pipeline-contract` 也改 `and-env-ready` 的 references。** → 它不碰 6 份 spec 的 Purpose 与 requirements，冲突面仅限文本；实现时先 rebase / 对账一次。
- **[取舍] spec 变短后，单看 spec 无法知道 skill 做什么。** → 这是指针式的预期代价：职责说明由 `SKILL.md` 的 `description` 与 `references/` 承载；spec 只回答「本项目采用了哪个 skill、权威正文在哪」。

## Migration Plan

1. 落 `norms/retired-names.yaml` 与 6 份 requirement → references 映射。
2. 清 32 处旧名；允许清单逐条复核。
3. 写 6 份 delta；直改 6 份主 spec 的 Purpose。
4. 写 `check_skill_contracts.py` + 单测；接入 `_shared` 测试套件；根 `AGENTS.md` §六 登记。
5. 跑 `openspec validate --strict`、`pytest skills/_shared/tests`、guard、`and update`、`check_skill_copy_sync.py`、旧名 grep。
6. 回滚：本 change 不改运行时行为，`git revert` 即可；无数据迁移。

## Open Questions

无。指针式目标形状、delta 与 Purpose 的分工、允许清单范围均已在讨论中确定；B（audit 验证）不在本 change。
