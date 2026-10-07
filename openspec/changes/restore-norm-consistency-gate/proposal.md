# Proposal

## Why

规范体系的**确定性守卫被删且无人接替**。自带的规范自一致性校验脚本（`.githooks/check-spec-consistency.sh`）于 2026-09-26 随整个 `.githooks/` 一起被删除（提交 `92d49c1`），此后没有任何东西承接规范文件层的机器判定。

后果有两重：

1. **契约悬空**。`openspec/specs/and-norm-audit/spec.md` 明确要求「确定性可判定项 SHALL 由脚本检查（**运行时发现规范体系自带的一致性校验脚本**）」——但该脚本已不存在，`and-norm-audit` Step 1 只能退化为「等价 lint」（由 AI 临时兜底），①⑥⑦ 与部分 ② 的判定可靠性下降。
2. **漂移无人拦**。闸门删除后的第二天（2026-09-27）发生 `rename-skills-and` 全体改名，根 `AGENTS.md` 中残留的旧 skill 名未被拦截；近期审计随即审出旧 skill 名、术语不一致、默认值内联等漂移。§六.2/§六.3/§六.4 本是为脚本设定的「挂载点」，闸门一缺，表述规范即失去牙齿。

「先建证据闸门，再放执行自动化」——现在缺的正是规范体系自己的证据件。

## What Changes

- **新增确定性一致性检查器**：`skills/_shared/tests/check_norms.py`，覆盖机器可判定项，对齐现有守卫（`check_*.py`）与既有 lint（`skills/and-openspec-upstream-audit/lint.py`）：
  - ① 层归属双向一致：读根 `AGENTS.md` §二 枚举成员，校验目录成员与 §二 声明互为一致（检查器不写死 `norms/`，由路由表自配置）
  - ② 引用目标存在 + `§x.y` 章节锚可解析
  - ④ 章号连续性（子节号与所属章序号对应）
  - ⑥ 元数据齐全且不重复（`**最后更新**` + `**版本**`）
  - ⑦ 无加粗承担模态、无散文 `SHALL`/`MUST`、无 `CRITICAL`/`IMPORTANT`/`WARNING` 类中英夹杂强调词
  - 输出 JSON + exit code
  - **治理约束**：每条检查必引一条规范依据（§六.1 / §六.2 / §六.3 / §六.4 及语言政策 §四；④ 章号按审计已声明的通用项口径），不得制造只活在脚本里的隐性规则
- **声明检查器位置**：在根 `AGENTS.md` §六 增设一行「规范一致性检查器」声明（单一权威：位置只在此处声明）。
- **`and-norm-audit` Step 1 落为可执行**：读规范体系根 `AGENTS.md` 的检查器声明 → 相对规范体系根解析路径 → 绝对路径运行 → 消费 JSON。
- **接入收口闸门**：将检查器纳入本仓库收口套件（`skills/_shared/tests` 的 pytest），使其可被规范体系开发自身的收口流程跑到，而非仅备查。
- **明确不改**：`openspec/specs/and-norm-audit/spec.md`（本变更**兑现**既有契约，无行为契约变化）、`norms/agents-defaults.yaml`、任何 skill 行为契约。
- **明确不含**（留后续）：
  - 修正 `norms/` 现状漂移（旧 skill 名、待裁决的边界项）→ 后续 S2「按闸门收敛规范漂移」
  - 旧脚本 #15「skills 不得硬编码 `AGENTS-*.md` 文件名」——该规则在现有 `norms/` 中无对应条款，本变更**不**引入该检查，待规则裁决后再定

## Capabilities

### New Capabilities

（无——规范内容变更，无新行为契约）

### Modified Capabilities

（无——规范内容（`AGENTS-*.md`）变更走 `skip_specs`；`and-norm-audit` 的行为契约不变，本变更只是兑现其既有「确定性项由脚本检查」要求）

## Impact

- **新增**：`skills/_shared/tests/check_norms.py`（若采用 pytest 接入则含薄封装 `skills/_shared/tests/test_check_norms.py`）
- **修改**：根 `AGENTS.md`（§六 一行声明）、`skills/and-norm-audit/SKILL.md`（Step 1 落法）
- **分发**：`skills/_shared/` 经 `and update` 下发至目标项目 `.opencode/skills/_shared/`（下游审计经根 `AGENTS.md` 指针回到 AndOps 仓库解析声明与脚本，可达）
- **不改**：主 spec（`skip_specs`）、`norms/AGENTS-*.md` 正文（漂移修正留 S2）、`norms/agents-defaults.yaml`
- **行为影响**：`and-norm-audit` Step 1 由「AI 兜底」回到「脚本判定」；本仓库收口多一道确定性闸门；下游项目审计同享（经指针）
