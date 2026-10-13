# Design

## Context

动机见 `proposal.md` - Why。约束（决定本设计取何路径）：

- `norms/AGENTS-deploy.md` §二：只约束跨仓**缝**（谁拥有什么 / 传什么 / 不变量），不约束两侧**机制**；§三 的缝 = 入口 `check --json` 的**退出码**（0 就绪 / 非 0 未就绪，含凭据缺失 reason、可判镜像就绪）。
- `norms/AGENTS-deploy.md` §七③ 已定义「无运行时」（执行机无法驱动入口 → 记账 + 提示「需在具备运行时的机器执行」），但触发条件写作「缺 `ssh` / POSIX shell 不可得」（旧 ssh 驱动模型的遗留）。
- `openspec/specs/and-readiness/spec.md` 是**采用声明**：要求 [禁止] 复述行为正文，且行为正文（`references/`）变更**不同步 spec、不产生 spec delta**。
- `norms/AGENTS.md` §六.9：规范内容（`AGENTS-*.md`）变更走 `skip_specs`，不建行为 spec；§六.7 主题单一权威。
- 目标机就绪的权威在 `and-machine`（`machine-standards.md`：机器就绪归本 skill、仅本仓、人工触发）；`and-readiness` 可分发，不得依赖 `and-machine`。
- 现状（本仓）：`skills/and-readiness/scripts/checks/check.sh` 在**技能所在机器**以 `bash` 驱动入口，以 `ENTRY_RC==0` 判 M0 绿，非零统一写「机器未就绪」。

## Goals / Non-Goals

**Goals:**

- 就绪面判据归正为**环境就绪**（决策 A），spec / 标准 / 脚本三处措辞一致。
- 落实 `norms/AGENTS-deploy.md` §七③：执行机非目标机 → **SKIP + 原因 + 引导**，与真红区分。
- 规范 §七 触发条件与执行模型一致（不再以「缺 `ssh`」为触发）。

**Non-Goals:**

- 不改入口（`deploy/*`）、不改任何项目仓。
- 不做 T2（`check.sh` 未消费 `exec-env.local.env` 的 `POSIX_SHELL`）、T3（多环境 `--env` 选择口径）、T4（入口「镜像清单全集」读数缺口）——留待单独立项。
- 不引入 `ENTRY_HOST` / 远端取数（ssh 驱动入口）——与入口本地化方向冲突。
- 不判机器底座就绪（机器域权威归 `and-machine`）。

## Decisions

### 决策1：就绪面判据 = 入口 `check` 退出码（环境就绪）

**选择**：`and-readiness` 就绪面 = 入口 `check --json` **退出码**（0 绿 / 非 0 红），语义明确为**环境就绪（含应用层与镜像）**；spec「机器」面描述与 `readiness-standards.md` §二 同步。

**理由**：跨仓缝只保证退出码 + reason；入口分层读数（如 `layers.reach`）是**项目机制**，§二 禁止 skill 绑定；机器底座就绪权威归 `and-machine`（仅本仓），可分发 skill 无从取得。

**替代方案**：读入口 `layers.reach` 判「真·机器就绪」（草案初版意图）——否决：把项目机制当缝，且需先把「分层机器读数」升为规范契约；确有需要时另立 change。

### 决策2：位置态判据 = 「入口未产出合法 JSON」

**选择**：M0 先按「入口是否产出可解析的 `overall`」分流：

- **有合法 JSON** → 按退出码判绿 / 红（环境就绪）。
- **无合法 JSON**（取不到 `overall`）→ 判 **SKIP（位置态 / §七③ 无运行时）**，reason 带 stderr 末行 + 引导「须在目标机 worktree 内执行；若已在目标机仍失败，属入口 / 实现问题，交人」。

**理由**：可运行的入口无论是否部署都会产出 JSON（myagent `check.sh` 恒 `emit_result` 并按 OVERALL 退出）；**产不出 JSON 即「执行机无法驱动入口」**，正是 §七③。以「有无 JSON」为判据**确定**，不依赖 stderr 文案。

**替代方案**：以 stderr 命中「缺凭据 / 工具链」特征串再判位置态（草案初版）——否决：`check.sh` **无**既有「位置 / 凭据」特征约定（唯一特征串是判定 `--json` 形态的 `未知参数.*--json`），自造特征串随入口文案变动即失效。

### 决策3：规范 §七 触发条件按新执行模型重写

**选择**：§七③ 触发条件由「缺 `ssh`；POSIX shell 不可得」改为「**执行机非目标机**（缺目标机工具链 / 凭据）；POSIX shell 不可得」；§七② 的「含凭据缺失」明确为**目标机**缺凭据（真② 未就绪），**本机**缺凭据归 ③ 位置态。处置列（「记账 + 提示」）不变。

**理由**：入口本地化后不再需要 ssh（`host_run` 取代 `ssh_run`），③ 的触发条件 stale。

**替代方案**：不动规范、只在 skill 内实现位置态——否决：③ 是规范定义的态，触发条件与执行模型不符会误导其他消费方（收口 / 看管 skill 亦读 §七）。

### 决策4：spec delta 只改「作用对象」的面描述

**选择**：spec delta 仅 MODIFIED「作用对象（宽诊断）」中「机器」面的描述（目标机就绪 → 环境就绪，经入口就绪读面观测）。行为规则（位置态处置等）仍只落 `references/readiness-standards.md`，**不**入 spec（依 and-readiness spec 的采用声明约束）。规范正文（`norms/`）变更走文件编辑、不建行为 spec（`norms/AGENTS.md` §六.9）。

**理由**：面描述是 spec 级 **scope 声明**，与事实不符会误导下游；行为细节属行为正文，spec 不复述。

### 决策5：本次不做 a②（远端取数）

**选择**：不引入 `ENTRY_HOST` / ssh 远端驱动入口。

**理由**：与入口本地化方向冲突（入口被刻意改为目标机本地执行）；正确用法是在目标机 worktree 内跑 `and-readiness`。「位置态 SKIP + 引导」是与新模型自洽的解。

## Risks / Trade-offs

- [无 JSON 时一律 SKIP，可能掩盖入口实现缺陷] → reason 带 stderr 末行 + 引导交人；且「项目实现面」以 `--help` 动词探测独立判定，位置态**不**传染给项目实现面。
- [决策 A 下，未部署时机器面判红] → 视为正确（环境就绪）；报告措辞写清「环境就绪（含应用 / 镜像）」，避免误读为机器故障。
- [规范 §七③ 触发条件变更波及其他消费方] → 仅改触发条件表述，处置列不变。**已核（3.2）**：`and-qualify`（`SKILL.md` L53、`references/verify-standards.md` L75 / L104 / L105）与 `and-admit`（`SKILL.md` L54、`references/integration-standards.md` L92 / L108）对 §七 的引用均只消费**处置列**（② 提示 + 记「未执行」；③ 记账 + 提示换机），不消费触发条件措辞 → **无需连带改动**。
- [「同一主题」判定] → 严格限定 T1，T2/T3/T4 明确排除，符合 `norms/AGENTS-openspec.md` §一。

## Migration Plan

- **apply**：改 `norms/AGENTS-deploy.md` §七、`skills/and-readiness/`（`SKILL.md` / `references/readiness-standards.md` / `scripts/checks/check.sh`）；归档时合并 `openspec/specs/and-readiness/spec.md`。
- **回滚**：`git revert`，无数据迁移。
- **验证**：
  - `openspec validate align-readiness-with-entry-local-model`
  - `python skills/_shared/tests/check_norms.py .`
  - `python -m pytest skills/_shared/tests`
  - 两端手测（**开发机侧已执行**）：开发机（缺 `age`）→ M0 SKIP + 位置原因（非 FAIL）✓。目标机侧（分支 worktree 内 → M0 按环境就绪判）**本 change 不作验收**：其「环境就绪红 / 绿」依赖 T3（多环境 `--env`，另立 change）与目标机供给刷新，超出范围（见 `tasks.md` 4.1「已废弃」）。
- **归档**：master 分支执行（`norms/AGENTS-openspec.md` §六）。

## Open Questions

（无。）
