# Proposal: define-openspec-admission-criteria

## Why

openspec 准入判据只有正向面，没有「何时不用」：

- `norms/flow/AGENTS-workbench.md` §一「适用场景」只给两个合取条件（「有实现物、有验证物」）+ 两类禁入（流程编排 / 纯探索），**未定义「验证物」**（纯文档 / 措辞级修改算不算有验证物）、无规模阈值、无免开通道。
- 反向约束只有 `norms/core/AGENTS-project.md:216`「[禁止] 直接向 master 提交开发工作」，而「开发工作」是否含纯文档改动亦未定义。
- 归档 design 早已承认缺口并要求另立 change：`openspec/changes/archive/2026-11-08-converge-dev-notes-action-taxonomy/design.md:22`「不动『纯文档轻量通道』（免 worktree / 免 change 直提 master）——那是迭代受理仪式，另立 change」。该 change 从未立项，权威长期缺位。

后果：单文件措辞级改动照开完整 change（proposal / design / tasks 全套）或停在待办，二者都合规；登记 / 派发 / 收口三处对同一改动可给两种读法，判据不可复核。

本 change 的派生影响：本批同树的 `add-trigger-mechanical-signals`（D-35）提供「触碰路径 → 应加载规范」的机械清单，本 change 复用同一路径集作为「改动规模」的判据输入——两个 change 共享同一个触碰面定义，避免造出第二份路径清单（§六.7）。

## What Changes

- **裁决三选（负向面 / 规模阈值 / 免开通道）**：三件都落，且互为一体——
  1. **负向面清单**：明确列举「不该开 change」的画像（纯措辞修订、单文件文档修正、配置值调整、注释与排版）。
  2. **规模阈值**：以「触碰路径集 + 行数」为判据（`files ≤ 3` 且 `changed lines ≤ 60` 且触碰路径 ⊆ 白名单），阈值落 `norms/agents-defaults.yaml` 的 `admission:` 段（可迭代默认值，§六.5）。
  3. **免开通道（轻量通道）**：阈值内 + 白名单内 + 无行为契约变更的改动，可免 worktree / 免 change 直接在 master 提交，但 [必须] 以 **commit trailer 留痕**（`Lightweight-Channel: <理由>`），并由机械守卫复核三项条件。
- **新增守卫 `skills/_shared/tests/check_lightweight_channel.py`**：对命中「轻量通道」的提交，校验 ① trailer 存在且理由非空；② 触碰路径 ⊆ 白名单；③ 规模 ≤ 阈值；④ 不带 `specs/` 或 `skills/**/SKILL.md` 的行为契约变更。任一不符 → 报红（这是**硬判据**，与 D-35 的 advisory 不同：通道本身是「免全流程」的授权，必须机械可验）。
- **判据正文落 `AGENTS-workbench.md` §一**：正向面保持现状，追加「负向面 / 规模阈值 / 免开通道」三条；判据施行细则（白名单、trailer 格式、守卫口径）落 `AGENTS-workbench.md` §一 之后。
- **`AGENTS-project.md` §5.3 补「开发工作」定义**：明确 [禁止] 直提 master 的「开发工作」= 触碰行为契约 / 部署面 / 规范正文的改动；文档措辞类改动按轻量通道处置（不再有「两侧都合规」的歧义）。

## Capabilities

### New Capabilities

（无。本仓 `openspec/` 只作变更工作台、不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。同上。）

## Impact

- `norms/flow/AGENTS-workbench.md` §一：追加负向面 / 规模阈值 / 免开通道三条（§一 仍是准入判据唯一权威）。
- `norms/core/AGENTS-project.md` §5.3：「开发工作」定义补一句 + 轻量通道指针。
- `norms/agents-defaults.yaml`：新增 `admission:` 段（白名单 / 阈值 / trailer 键名）。
- `skills/_shared/tests/check_lightweight_channel.py` + `test_check_lightweight_channel.py`：新增（守卫与单测）。
- `docs/reference/norm-map.md`：无需改（无新增规范文件，只改既有条款）。
- 不改：`AGENTS.md` §六.9（工作台边界不变）；`AGENTS-workbench.md` §三 钩子表（阶段检查对象不同）。
- **BREAKING（流程面）**：此前「小改也必须开 change」的默认读法被显式取代；存量无追溯（只对新提交生效）。

## 触碰路径

```text
norms/flow/AGENTS-workbench.md
norms/core/AGENTS-project.md
norms/agents-defaults.yaml
skills/_shared/tests/check_lightweight_channel.py
skills/_shared/tests/test_check_lightweight_channel.py
```
