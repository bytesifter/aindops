# Proposal

## Why

`and-localenv-govern` 的动作边界是「catalog ∪ 机器声明」，而 catalog 是**白名单**：一个对象能被发现的唯一前提，是有人先把它写进 `locations/win.clean.tsv`。这条前提在「应用已卸载、目录却还在」的场景下系统性失效：

| 观测项 | 实测值 | 说明 |
|---|---:|---|
| `~/.workbuddy` | 709.7 MB | 最后真实使用 2026-09-13；mtime 被 teamai 重写刷新到 2026-10-12；23 次运行账本**零行** |
| `.ai_completion` | 4.5 MB / 253 天 | 只剩 `.code_contribution` / `.ripgrep` / `config.json`，同样零行 |
| `.sheetagent` | 0 MB / 52 天 | 只剩 `logs/`，零行 |
| `.redhat` | 0 MB / 348 天 | 只剩 `anonymousId`，零行 |
| 注册表对 `~/.<tool>` 覆盖率 | ≈ 7% | 41 个点目录真命中 3 个 |
| npm 全局包覆盖的在用 CLI | 5 个 | 全部不在 189 条注册表登记里 |

判据侧还有第二层失效：`age-sweep` 取子树最大 mtime，而分发器（teamai / arkcli）会在应用卸载后继续往目录写配置，把 mtime 刷新成「活跃」。实测 `.copilot`（进程正在跑）与 `~/.codebuddy`（三层全空）mtime 完全相同，都是 2026-10-12——**同一个数字同时对应活与死，mtime 不是判据**。

本轮同时实测了成本：4 容器 depth 1 的目录级遍历 316 个目录 / 39 ms，八路存活信号合计约 1.5 s；而文件级递归家目录需 107.9 s / 45.99 万文件。**缺的不是性能，是观测维度。**

## What Changes

- 新增**存活探针（liveness probe）观测通道**：在 scan 阶段对用户容器目录做目录级存活判定，输出 `alive` / `orphan` / `undetermined` 三态。
- **只观测、不动作**：探针不产生 candidate、不进清理执行器，只进报告与建议箱。动作边界仍是 `catalog ∪ 机器声明`，安全红线不变。
- **八路信号取「或」判活**（任一命中即 `alive`）：进程表 / PATH / npm 全局包 / 注册表 Uninstall / 用户级安装目录 / UserAssist / MuiCache / AppSwitched。
- **两档置信度，本 change 只实现 A 档**：
  - A 档：目录内存在已知**分发器 marker** 且八路信号全无命中 → `orphan`（精确签名）；
  - B 档：无 marker、八路全无命中 → 仍记 `undetermined`，不进候选（理由见 `design.md`）。
- **探针失败 ≠ 无主**：任一信号自身失败 → 结论降级为 `undetermined`，[禁止] 判 `orphan`。此语义与现有 unknown 扫描「超限即丢弃」相反，需在标准里显式区分。
- **扫描面**：`%USERPROFILE%` / `%LOCALAPPDATA%` / `%APPDATA%` / `%PROGRAMDATA%` 四容器，depth 1 常开；depth 2 由参数控制（默认关）。
- **体积懒加载 + 全局预算**：只对 `orphan` 结算体积，受新增全局预算约束；预算耗尽记「未结算」，不阻塞整轮。
- **八路信号全量落盘**：本 change 只消费 A 档，但八路信号结果全部写入产物，为后续 B 档的噪声评估积累历史。

## Capabilities

### New Capabilities

（无——本 change 扩展既有能力的行为，不新建能力。）

### Modified Capabilities

- `and-localenv-govern`: 新增存活探针观测通道——三态判定、八路信号取或、A 档精确签名、探针失败降级纪律、扫描面与深度、体积懒加载与全局预算；报告新增「孤儿候选」节；建议箱新增一类信号。

## Impact

- **实现**：`skills/and-localenv-govern/scripts/lib/scan.ps1`（新增探针通道与三态判定）、新增 `scripts/lib/probe.ps1`（八路信号采集与归一化）、`scripts/lib/config.ps1`（扫描面与预算默认值）、`scripts/lib/report.ps1`（「孤儿候选」节与建议箱信号）、`scripts/host-govern.ps1`（参数接线）。
- **标准**：`references/cleanup-standards.md` 新增探针章节（三态语义、信号表、失败降级、体积预算、与 unknown 的判据边界），版本递增。
- **SKILL.md**：入参表新增扫描面 / 深度 / 体积预算三项；义务条目新增「孤儿候选只建议、[禁止] 删除」与「探针失败必须落 undetermined」；安全红线**不改**。
- **声明面**：`.opencode/andops.yaml` 可声明扫描面与预算（可选，缺项走兜底）。
- **catalog**：不改。本 change 刻意不新增 catalog 行——探针的价值正是在 catalog 之外。
- **测试**：新增探针三态矩阵、信号取或、失败降级、体积预算耗尽、与 unknown 判据不重叠五组断言；既有断言须保持全绿。
- **兼容性**：既有 `unknown` 扫描、六种清理机制、`subtree_seconds` 语义全部不变；探针是并列新增通道。
- **明确不在范围**：ACL DENY 导致的删除失败（执行层）不在本 change，语义独立，另立 change。
- **下游**：该 skill `distribute: false`，目标项目拿不到。
